"""Offline checks for this snapshot. --media additionally requires FFmpeg and ffprobe."""
import argparse
import csv
import hashlib
import json
import re
import shutil
import statistics
import struct
import subprocess
import sys
from collections import Counter
from datetime import datetime
from pathlib import Path, PurePosixPath

ROOT = Path(__file__).resolve().parents[1]


def check(ok, message):
    if not ok:
        raise ValueError(message)


def local(name):
    p = PurePosixPath(name)
    check(not (p.is_absolute() or '..' in p.parts or ':' in name or '\\' in name),
          f'Invalid relative name: {name}')
    path = (ROOT / name).resolve()
    check(ROOT in path.parents and path.is_file(), f'Missing or external file: {name}')
    return path


def read(name):
    return json.loads(local(name).read_text(encoding='utf-8'))


def sha(data):
    return hashlib.sha256(data).hexdigest()


def valid_hash(text):
    return re.fullmatch('[0-9a-f]{64}', text) is not None


def verify_manifest():
    entries = set()
    for line in local('SHA256SUMS').read_text(encoding='utf-8').splitlines():
        checksum, name = line.split('  ', 1)
        check(valid_hash(checksum) and name not in entries, f'Invalid checksum entry: {name}')
        path = local(name)
        h = hashlib.sha256()
        with path.open('rb') as f:
            for block in iter(lambda: f.read(1024 * 1024), b''):
                h.update(block)
        check(h.hexdigest() == checksum, f'File checksum changed: {name}')
        entries.add(name)
    check({'README.md', 'index.html', 'data/runs.csv', 'scripts/verify.py'} <= entries,
          'Incomplete SHA256SUMS')
    print(f'OK   {len(entries)} published files match SHA256SUMS')


def check_tela(key, rec, recipe, models):
    cfg = rec['settings']
    check(recipe['input'] == rec['prompt'] and recipe['models'] == rec['models'],
          f'{key} prompt or model list')
    args = ['render', '--models', '{models}', '--checkpoint', '{models}/' + models[cfg['model']]['path'],
            '--text-encoder', '{models}/' + models[cfg['text-encoder']]['path']]
    for option in ('dit', 'text', 'vae-video-dec'):
        args.extend(['--quant', option + '=' + cfg[option]])
    lora = cfg['lora']
    if lora != 'none':
        name, scale, mode = lora.split(':')
        check(name in rec['models'] and mode == 'branch', f'{key} LoRA')
        lora = '{models}/' + models[name]['path'] + ':' + scale + ':' + mode
    args.extend(['--lora', lora, '--size', f"{cfg['width']}x{cfg['height']}"])
    for option in ('frames', 'steps', 'seed', 'sampler', 'cfg', 'shift', 'audio', 'spark', 'spark-topk'):
        if option in cfg:
            args.extend(['--' + option, str(cfg[option])])
    args.extend(['--crf', str(int(cfg['crf'])), '--preview', 'off', '--offline',
                 '--prompt', '@{prompt}', '-o', '{output}'])
    check(args == recipe['argv'], f'{key} CLI recipe vs recorded settings')
    check(recipe['diagnostic'] == (key in {'T00', 'T11', 'T15', 'D01'}), f'{key} warning flag')
    if key != 'T00':
        event = rec['event']
        seconds = float(re.search(r'\btotal=([0-9.]+)s', event['raw_perf'])[1])
        check(seconds == event['seconds'], f'{key} perf total')
        if key != 'D01':
            check_profile(key, rec)


def check_profile(key, rec):
    event = rec['event']
    line = event['raw_perf']
    mem = event['sampling_memory']
    found = re.search(r'streamed_blocks=(\d+)/(\d+)', line)
    check(found and tuple(map(int, found.groups())) == (event['streamed_blocks'], 50),
          f'{key} streamed_blocks')
    check(mem['resident_blocks'] + event['streamed_blocks'] == mem['total_blocks'] == 50,
          f'{key} total blocks')
    check(f"vram_plan=resident={mem['resident_blocks']}/50,ring={mem['ring']}," in line and
          f"qkv_chunk={mem['qkv_chunk']}," in line, f'{key} vram_plan')
    for name, recorded in event['phase_s'].items():
        match = re.search(r'\b' + re.escape(name) + r'=([\d.]+)s\b', line)
        check(match and float(match[1]) == recorded, f'{key} {name} timing')
    peak = re.search(r'peak_vram=([\d.]+)GiB', line)
    check(peak and float(peak[1]) == event['peak_vram_gib'], f'{key} peak VRAM')
    check(any(s.startswith('cache prompt=' + event['prompt_cache'] + ' ') for s in event['excerpt']),
          f'{key} prompt cache')
    check(round(100 * event['phase_s']['dit'] / event['seconds'], 3) == event['denoise_pct'],
          f'{key} DiT share')
    check(round(event['seconds'] * 24 / rec['settings']['frames'], 3) == event['compute_s_per_video_s'],
          f'{key} seconds per output second')


def print_report(data):
    """Reproduce the performance table without requesting a render."""
    runs = data['runs']
    tela = {k: runs[k] for k in sorted(runs) if k.startswith('T') and runs[k]['group'] == 'experiment'}
    print('\nTela 0.5.24   timings in seconds   peak in GiB')
    print(' ID    frames cache     enc     DiT    VAE    total     wall   peak  resident/streamed   DiT %   s/out-s')
    for k, rec in tela.items():
        ev = rec['event']
        phase = ev['phase_s']
        memory = ev['sampling_memory']
        total = ev['seconds']
        n = rec['settings']['frames']
        print(f" {k}  {n:>6}   {ev['prompt_cache']:<5} {phase['enc']:6.2f}  {phase['dit']:6.2f} "
              f"{phase['vae']:6.2f}  {total:7.2f}  {ev['wall_s']:7.2f} {ev['peak_vram_gib']:6.2f}"
              f"      {memory['resident_blocks']:2}/{ev['streamed_blocks']:<2}          "
              f"{100 * phase['dit'] / total:5.1f}     {24 * total / n:5.2f}")
    for state in ('hit', 'miss'):
        enc = [v['event']['phase_s']['enc'] for v in tela.values() if v['event']['prompt_cache'] == state]
        print(f"Cache {state}  n={len(enc)}  enc min/median/max "
              f"{min(enc):.2f} / {statistics.median(enc):.2f} / {max(enc):.2f} s")
    graphs = Counter(re.search(r'\bcuda_graph=(\S+)', v['event']['raw_perf'])[1]
                     for v in tela.values())
    for value, count in graphs.most_common():
        print(f'CUDA Graph {value}: {count}')
    short, long = tela['T03']['event'], tela['T12']['event']
    print('Street T12/T03  frames {:.2f}  DiT {:.2f}  VAE {:.2f}  total {:.2f}  wall {:.2f}'.format(
        tela['T12']['settings']['frames'] / tela['T03']['settings']['frames'],
        long['phase_s']['dit'] / short['phase_s']['dit'], long['phase_s']['vae'] / short['phase_s']['vae'],
        long['seconds'] / short['seconds'], long['wall_s'] / short['wall_s']))
    for prefix, engine in [('T', 'Tela'), ('C', 'ComfyUI')]:
        primary = [runs[f'{prefix}{i:02}'] for i in range(1, 10)]
        for n in (124, 362):
            times = [rec['event']['seconds'] for rec in primary if rec['settings']['frames'] == n]
            print(f'{engine} {n}f  n={len(times)}  primary group median {statistics.median(times):.3f} s')


def check_comfy(key, rec, graph, text):
    cfg = rec['settings']
    ui = read(rec['comfyui_ui'])
    nodes = {str(n['id']): n for n in ui['nodes']}
    check(len(nodes) == len(ui['nodes']) and nodes.keys() == graph.keys(), f'{key} node IDs')
    links = {link[0]: link[1:5] for link in ui['links']}
    used = set()
    # Editor controls and export defaults do not all appear in the API request.
    extra = {
        '8': {'control_after_generate': 'fixed'},
        '15': {'bit_depth': 'auto', 'color_space': 'sRGB', 'chroma_subsampling': 'auto', 'codec': 'none'},
        '16': {'codec': 'auto'},
    }
    for idx, node in nodes.items():
        label = f'{key} node {idx}'
        check(node['type'] == graph[idx]['class_type'] and node.get('mode', 0) == 0, label + ' type')
        widgets = node.get('widgets_values_named') or {}
        check(list(widgets.values()) == (node.get('widgets_values') or []), label + ' widget order')
        expected = dict(widgets)
        for port, inp in enumerate(node.get('inputs', [])):
            link_id = inp.get('link')
            if link_id is None:
                continue
            source, slot, target, dest_slot = links[link_id]
            check((str(target), dest_slot) == (idx, port), label + ' link destination')
            check(link_id in nodes[str(source)]['outputs'][slot]['links'], label + ' link source')
            used.add(link_id)
            expected[inp['name']] = [str(source), slot]
        check(expected == (graph[idx]['inputs'] | extra.get(idx, {})), label + ' UI vs API')
    check(len(ui['links']) == len(used) == len(links), f'{key} orphan link')

    inp = {k: node['inputs'] for k, node in graph.items()}
    route = ['17', 0] if '17' in inp else ['6', 0]
    check(inp['10']['model'] == inp['11']['model'] == route, f'{key} shift routing')
    if '17' in inp:
        check(inp['17'] == {'model': ['6', 0], 'shift_video': 6, 'shift_audio': 3}
              and cfg['shift'] == '6/3', f'{key} shift override')
    else:
        check(cfg['shift'] == 'installed default 12/3', f'{key} default shift')
    check(inp['7']['prompt'] == text, f'{key} embedded prompt')
    actual = {
        'model': inp['1']['unet_name'], 'encoder': inp['2']['clip_name'],
        'video_vae': inp['3']['vae_name'], 'audio_vae': inp['4']['vae_name'],
        'lora': inp['5']['lora_name'], 'strength': inp['5']['strength_model'],
        'use_lora': inp['6']['switch'], 'width': inp['7']['width'], 'height': inp['7']['height'],
        'frames': inp['7']['length'], 'seed': inp['8']['noise_seed'], 'sampler': inp['9']['sampler_name'],
        'steps': inp['10']['steps'], 'scheduler': inp['10']['scheduler'], 'denoise': inp['10']['denoise'],
        'guider': graph['11']['class_type'], 'fps': f"{int(inp['15']['fps'])}/1",
        'video': inp['16']['format.codec'], 'crf': inp['16']['format.codec.encoding.crf'],
    }
    for name, value in actual.items():
        check(cfg[name] == value, f'{key} recorded {name}')
    check({actual[x] for x in ('model', 'encoder', 'video_vae', 'audio_vae', 'lora')} ==
          set(rec['models']), f'{key} model dependencies')
    event = rec['event']
    check((event['end_ms'] - event['start_ms']) / 1000 == event['seconds'], f'{key} timing')
    for field, ms in [('started_at', 'start_ms'), ('ended_at', 'end_ms')]:
        check(round(datetime.fromisoformat(event[field]).timestamp() * 1000) == event[ms], f'{key} {field}')


def check_records(data, pairs):
    runs = data['runs']
    with local('data/runs.csv').open(encoding='utf-8-sig', newline='') as f:
        rows = list(csv.DictReader(f))
    api = read('workflows/comfy-api.json')
    tela = read('workflows/tela.json')
    models = read('data/models.json')
    check(len(models) == 10, 'Model count')
    for name, d in models.items():
        check(valid_hash(d['sha256']) and d['path'].endswith('/' + name)
              and d['source'].endswith('/' + name) and d['bytes'] > 0, 'Model record ' + name)
    check(len(tela) == 20 and len(api) == 27 and not api.keys() & tela.keys(), 'Recipe counts')
    check(len(rows) == 47 and {r['id'] for r in rows} == runs.keys() == api.keys() | tela.keys(), 'Run IDs')
    exp = {k for k, v in runs.items() if v['group'] == 'experiment'}
    check(len(exp & tela.keys()) == 18 and len(exp & api.keys()) == 27 and
          runs.keys() - exp == {'T00', 'D01'}, 'Experiment groups')
    for row in rows:
        k = row['id']
        rec = runs[k]
        cfg = rec['settings']
        raw = local(rec['prompt']).read_bytes()
        check(sha(raw) == rec['prompt_file_sha256'], f'{k} prompt file hash')
        plain = raw.rstrip() if k in tela else raw
        check(sha(plain) == cfg['prompt_sha256'] == row['prompt_sha256'], f'{k} prompt hash')
        check(rec['group'] == row['group'] and rec['topic'] == row['topic']
              and rec['prompt'] == row['prompt'], f'{k} CSV ID fields')
        check((float(row['elapsed_s']) if row['elapsed_s'] else None) == rec['event']['seconds'],
              f'{k} elapsed time')
        check((row['shared_video'] or None) == rec.get('video_file'), f'{k} shared video link')
        if k.startswith('T') and k in exp:
            event = rec['event']
            for phase in ('enc', 'dit', 'vae'):
                check(float(row[phase + '_s']) == event['phase_s'][phase], f'{k} {phase} CSV')
            for attr in ('peak_vram_gib', 'streamed_blocks', 'wall_s'):
                check(float(row[attr]) == event[attr], f'{k} {attr} CSV')
            check(row['prompt_cache'] == event['prompt_cache'], f'{k} cache CSV')
        for field in ('frames', 'width', 'height', 'seed', 'sampler', 'steps'):
            check(str(cfg[field]) == row[field], f'{k} CSV {field}')
        check(cfg['shift'].split()[-1] == row['shift_video'] + '/' + row['shift_audio'], f'{k} CSV shift')
        check(rec['video']['nb_frames'] == row['frames'] and cfg['fps'] == '24/1', f'{k} video metadata')
        check(set(rec['models']) <= models.keys(), f'{k} unknown model')
        if k in exp:
            check(rec['distinct_frames'] == cfg['frames'], f'{k} original frame count')
        for field in ('video_sha256', 'audio_sha256'):
            check(valid_hash(row[field]) and row[field] == rec['metrics'][field], f'{k} {field}')
        if k in api:
            check(row['workflow'] == rec['comfyui_ui'], f'{k} UI filename')
            check_comfy(k, rec, api[k], raw.decode('utf-8'))
        else:
            check(row['workflow'] == 'workflows/tela.json#' + k, f'{k} recipe name')
            check_tela(k, rec, tela[k], models)
    check(len(pairs) == 30, 'Pair count')
    seen = set()
    for key, pair in pairs.items():
        a, b = (runs[pair[s]]['settings'] for s in ('a', 'b'))
        changes = {name: [a.get(name), b.get(name)] for name in a.keys() | b.keys()
                   if a.get(name) != b.get(name)}
        check(changes == pair['diff'], key + ' recorded A/B changes')
        check(0 <= pair['frame'] < min(a['frames'], b['frames']) and
              abs(pair['frame'] / 24 - pair['seconds']) < 0.00001, key + ' frame/time')
        local(pair['image'])
        seen.update((pair['a'], pair['b']))
        for side in ('a', 'b'):
            check(valid_hash(pair['rgb24_sha256_' + side]), f'{key} {side} frame hash')
    for name, panels in data['panels'].items():
        local(name)
        for p in panels:
            seen.update((p['a'], p['b']))
    check(seen == runs.keys(), 'Image coverage')
    check(set(data['material']) == {'T00', 'T01', 'T02', 'T10', 'T15', 'C25', 'C26', 'guide'},
          'Expected seven original clips and one guide')
    for k, media in data['material'].items():
        check(local(media['file']).stat().st_size == media['bytes'], f'{k} file size')
        if k != 'guide':
            check(media['file'] == runs[k]['video_file'], f'{k} video location')
            check(media['ffmpeg_streamcopy'] and all(media[s] == runs[k]['metrics'][s]
                  for s in ('video_sha256', 'audio_sha256')), f'{k} original stream reference')
    print('OK   45 experiments + T00 + D01, 20 Tela recipes, 27 ComfyUI editor/API pairs')
    print('OK   30 A/B differences, image coverage of 47 IDs, 10 model references (weights not included)')


def decode(path, *args):
    return subprocess.check_output(['ffmpeg', '-nostdin', '-v', 'error', '-xerror', '-threads', '4',
                                    '-i', str(path), *args])


def check_media(data, pairs):
    check(shutil.which('ffmpeg') and shutil.which('ffprobe'), 'Need ffmpeg and ffprobe on PATH')
    files = data['material']
    check(len(files) == 8, 'Video count')
    for k, m in files.items():
        path = local(m['file'])
        info = json.loads(subprocess.check_output(['ffprobe', '-v', 'error', '-show_streams',
                                                   '-show_format', '-of', 'json', str(path)]))
        check(not {'prompt', 'workflow', 'comment'} & info['format']['tags'].keys(), f'{k} private metadata')
        v, a = info['streams']
        size = (1440, 606, 600) if k == 'guide' else (1344, 768, data['runs'][k]['settings']['frames'])
        check((v['width'], v['height'], int(v['nb_frames'])) == size and v['r_frame_rate'] == '24/1',
              f'{k} size or rate')
        check((v['codec_name'], a['codec_name']) == ('h264', 'aac'), f'{k} codecs')
        check(abs(float(a['duration']) - size[2] / 24) < 0.12, f'{k} audio duration')
        for track, field in [('v', 'video_sha256'), ('a', 'audio_sha256')]:
            raw = decode(path, '-map', '0:' + track + ':0', '-c', 'copy', '-f', 'hash', '-hash', 'sha256', '-')
            check(raw.decode().strip().split('=')[-1] == m[field], f'{k} {track} stream hash')
        hashes = decode(path, '-map', '0:v:0', '-map', '0:a:0', '-fps_mode', 'passthrough', '-f', 'framehash', '-')
        images = [s.rsplit(b',', 1)[-1] for s in hashes.splitlines() if s.startswith(b'0,')]
        check(len(images) == size[2] and any(s.startswith(b'1,') for s in hashes.splitlines()),
              f'{k} decode incomplete')
        if k != 'guide':
            check(len(set(images)) == size[2], f'{k} repeated frames')
        print(f'OK   {k}  {size[2]} frames, audio, both stream hashes', flush=True)
    for key, pair in pairs.items():
        path = local(pair['image'])
        if path.suffix != '.png':
            continue
        with path.open('rb') as f:
            check(struct.unpack('>II', f.read(24)[16:]) == (2720, 928), key + ' PNG size')
        for side, left in [('a', 12), ('b', 1364)]:
            expected = pair['rgb24_sha256_' + side]
            crop = decode(path, '-vf', f'format=rgb24,crop=1344:768:{left}:146',
                          '-frames:v', '1', '-pix_fmt', 'rgb24', '-f', 'rawvideo', '-')
            check(sha(crop) == expected, f'{key} {side} PNG pixels')
            source = files.get(pair[side])
            if source:
                n = pair['frame']
                rgb = decode(local(source['file']), '-vf', f'trim=start_frame={n}:end_frame={n+1},format=rgb24',
                             '-frames:v', '1', '-pix_fmt', 'rgb24', '-f', 'rawvideo', '-')
                check(sha(rgb) == expected, f'{key} {side} video pixels')
    print('OK   5 PNG pairs vs reference hashes, including 3 pairs vs bundled MP4s')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--media', action='store_true', help='Decode bundled clips and check exact RGB frames')
    parser.add_argument('--report', action='store_true', help='Recompute timings and memory statistics from the archived events')
    args = parser.parse_args()
    verify_manifest()
    data, pairs = read('data/evidence.json'), read('data/pairs.json')
    check_records(data, pairs)
    if args.report:
        print_report(data)
    if args.media:
        check_media(data, pairs)


if __name__ == '__main__':
    try:
        main()
    except (OSError, ValueError, TypeError, KeyError, IndexError, subprocess.CalledProcessError) as exc:
        sys.exit('FAILED: ' + str(exc))

