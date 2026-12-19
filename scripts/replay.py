"""Inspect/export the archived recipes. Rendering requires an explicit --run flag."""
import argparse
import csv
import hashlib
import json
import os
import shlex
import subprocess
import sys
import time
from datetime import datetime
from pathlib import Path
from urllib import error, request

ROOT = Path(__file__).resolve().parents[1]
LOCAL = ROOT / 'local'


def read(file):
    return json.loads((ROOT / file).read_text(encoding='utf-8'))


def store(file, data):
    file.parent.mkdir(parents=True, exist_ok=True)
    with file.open('x', encoding='utf-8', newline='\n') as stream:
        json.dump(data, stream, ensure_ascii=False, indent=2)
        stream.write('\n')


def sha256(file):
    h = hashlib.sha256()
    with file.open('rb') as stream:
        for buf in iter(lambda: stream.read(8 * 1024 * 1024), b''):
            h.update(buf)
    return h.hexdigest()


def check_models(root, names, *, full):
    manifest = read('data/models.json')
    bad = []
    for name in names:
        record = manifest[name]
        file = root / record['path']
        if not file.is_file():
            reason = 'missing'
        elif file.stat().st_size != record['bytes']:
            reason = 'different length'
        elif full and sha256(file) != record['sha256']:
            reason = 'SHA-256 mismatch'
        else:
            reason = None
        if reason:
            bad.append(f'{reason}: {file}\n  {record["source"]}')
        else:
            print('SHA-256 OK' if full else 'Size OK', record['path'], flush=True)
    if bad:
        raise ValueError('\n'.join(bad))


def command(recipe, models, dest, exe):
    prompt = (ROOT / recipe['input']).resolve()
    paths = dict(models=str(models), prompt=str(prompt), output=str(dest))
    argv = []
    for arg in recipe['argv']:
        if arg.startswith('{models}/'):
            arg = arg.replace('/', os.sep)
        argv.append(arg.format(**paths))
    return [exe, *argv]


def do_tela(cmd, job, output, models):
    for d in ['cache', 'tmp', 'spill', 'cuda']:
        (LOCAL / d).mkdir(parents=True, exist_ok=True)
    env = dict(os.environ, TELA_MODELS=str(models), TELA_OUTPUT_DIR=str(job),
               TELA_CACHE=str(LOCAL / 'cache'), TELA_SPILL_DIR=str(LOCAL / 'spill'),
               CUDA_CACHE_PATH=str(LOCAL / 'cuda'), TELA_OVERWRITE='0',
               TEMP=str(LOCAL / 'tmp'), TMP=str(LOCAL / 'tmp'))
    store(job / 'command.json', {'argv': cmd})
    print('Log:', job / 'render.log', flush=True)
    start = time.monotonic()
    with (job / 'render.log').open('xb') as log:
        proc = subprocess.run(cmd, cwd=job, env=env, stdout=log, stderr=subprocess.STDOUT)
    wall = time.monotonic() - start
    store(job / 'status.json', {'returncode': proc.returncode, 'wall_s': round(wall, 3)})
    if proc.returncode or not output.exists() or not output.stat().st_size:
        raise RuntimeError(f'No usable result. Check {job / "render.log"}')
    print(output, f'({wall:.1f} s wall time)')


def queue_comfy(graph, job, port):
    # The API accepts a prompt graph. The history ID can be used to locate the output.
    url = f'http://127.0.0.1:{port}'
    body = json.dumps({'prompt': graph}, ensure_ascii=False).encode('utf-8')
    req = request.Request(url + '/prompt', data=body,
                          headers={'Content-Type': 'application/json'})
    store(job / 'request.json', graph)
    # No automatic resubmission if the connection is lost.
    try:
        with request.urlopen(req, timeout=60) as result:
            response = json.load(result)
    except error.HTTPError as exc:
        raise RuntimeError(exc.read().decode('utf-8', 'replace')[:2000]) from exc
    except (TimeoutError, error.URLError, ConnectionError) as exc:
        raise RuntimeError(f'Check the local ComfyUI queue before retrying: {exc}') from exc
    store(job / 'submission.json', response)
    if 'prompt_id' not in response:
        raise RuntimeError(f'No prompt ID. Check {job}')
    print('Submitted once. Inspect progress in ComfyUI:', url)
    print('History:', url + '/history/' + response['prompt_id'])
    print('Look in the server output directory for', graph['16']['inputs']['filename_prefix'])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('id', nargs='?', type=str.upper)
    parser.add_argument('--list', action='store_true', help='List all recorded run IDs')
    parser.add_argument('--models', type=Path, help='Root containing diffusion_models, text_encoders, vae, loras')
    parser.add_argument('--tela', default='tela', help='Tela executable, on PATH or a full path')
    parser.add_argument('--port', type=int, default=8188, help='Local ComfyUI API port')
    parser.add_argument('--check-models', action='store_true', help='Read all bytes of the selected weights and check SHA-256')
    action = parser.add_mutually_exclusive_group()
    action.add_argument('--export', action='store_true', help='Write one JSON recipe without executing')
    action.add_argument('--run', action='store_true', help='Run Tela or post once to the local ComfyUI queue')
    args = parser.parse_args()
    with (ROOT / 'data/runs.csv').open(encoding='utf-8-sig', newline='') as stream:
        rows = {row['id']: row for row in csv.DictReader(stream)}
    if args.list:
        for r in rows.values():
            print(r['id'], r['engine'], r['topic'], r['frames'] + 'f', r['sampler'],
                  r['shift_video'] + '/3', r['lora'], 'seed', r['seed'], r['group'])
        return
    if args.id not in rows:
        parser.error('Provide an ID, e.g. T01, C02 or use --list')
    key = args.id
    row = rows[key]
    rec = read('data/evidence.json')['runs'][key]
    is_tela = row['engine'] == 'Tela'
    if not 1 <= args.port <= 65535:
        parser.error('--port must be 1..65535')
    if (args.check_models or (is_tela and args.run)) and args.models is None:
        parser.error('Use --models with the root of your local model library')
    models = (args.models or Path('models')).resolve()
    prompt = ROOT / rec['prompt']
    if sha256(prompt) != rec['prompt_file_sha256']:
        parser.error(f'Prompt differs from the archive: {prompt}. Use a copy for new experiments.')
    if is_tela:
        recipe = read('workflows/tela.json')[key]
        if recipe['diagnostic']:
            print('Diagnostic configuration. It may produce noise, ghosting or unusually slow results.')
    else:
        recipe = read('workflows/comfy-api.json')[key]
        print('ComfyUI editor:', ROOT / rec['comfyui_ui'])
    if args.check_models or (args.run and args.models is not None):
        check_models(models, rec['models'], full=args.check_models)
    if args.export:
        suffix = '.tela.json' if is_tela else '.api.json'
        file = LOCAL / (key + suffix)
        store(file, recipe)
        print(file)
        return
    job = LOCAL / (key + '-' + datetime.now().strftime('%Y%m%d-%H%M%S-%f'))
    if is_tela:
        exe = str(Path(args.tela).resolve()) if Path(args.tela).is_file() else args.tela
        output = job / (key + '.mp4')
        cmd = command(recipe, models, output, exe)
        print(subprocess.list2cmdline(cmd) if os.name == 'nt' else shlex.join(cmd))
    else:
        print('Graph:', key, 'nodes:', len(recipe), 'seed:', row['seed'],
              'shift:', row['shift_video'] + '/3', 'frames:', row['frames'])
    if not args.run:
        print('Preview only. No render or API request.')
        return
    job.mkdir(exist_ok=False, parents=True)
    if is_tela:
        do_tela(cmd, job, output, models)
    else:
        queue_comfy(recipe, job, args.port)


if __name__ == '__main__':
    try:
        main()
    except (OSError, RuntimeError, ValueError) as exc:
        sys.exit(str(exc))

