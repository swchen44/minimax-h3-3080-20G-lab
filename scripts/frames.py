"""Export an A/B still from two videos at a zero-based frame number, with FFmpeg."""
import argparse
import json
import shutil
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / 'data'


def read(name):
    return json.loads((DATA / name).read_text(encoding='utf-8'))


def find_font(path=None):
    choices = [path] if path else [
        'C:/Windows/Fonts/msjhbd.ttc', 'C:/Windows/Fonts/msjh.ttc',
        '/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc',
        '/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc',
        '/System/Library/Fonts/PingFang.ttc']
    for item in choices:
        if Path(item).is_file():
            return Path(item).resolve().as_posix().replace(':', '\\:')
    raise SystemExit('Pass --font with the path to a Chinese font (.ttc or .ttf).')


def validate_video(file, frame):
    info = json.loads(subprocess.check_output([
        'ffprobe', '-v', 'error', '-select_streams', 'v:0',
        '-show_entries', 'stream=width,height,nb_frames,r_frame_rate',
        '-of', 'json', str(file)]))['streams'][0]
    if (info['width'], info['height'], info['r_frame_rate']) != (1344, 768, '24/1'):
        raise ValueError(f'Expected 1344 x 768 at 24 fps in {file}')
    if frame >= int(info['nb_frames']):
        raise ValueError(f'Frame out of range for {file}')


def render(pair_id, pair, runs, videos, dest, font, *, overwrite=False):
    # Each picture is kept at 1344x768. Captions occupy the top margin only.
    args = ['ffmpeg', '-nostdin', '-v', 'error', '-xerror', '-y' if overwrite else '-n',
            '-filter_complex_threads', '3']
    filters = []
    for j, (side, file) in enumerate(zip(('a', 'b'), videos)):
        if not file.is_file():
            raise FileNotFoundError(file)
        n = pair['frame']
        validate_video(file, n)
        args += ['-threads', '3', '-i', str(file)]
        run_id = pair[side]
        run = runs[run_id]
        cfg = run['settings']
        color = 'F4BF86' if j == 0 else '90DDC2'
        x = 4 if j else 12
        t = run['event']['seconds']
        elapsed = f'{t:.2f} s' if t is not None else '時間未記錄'
        main = f"{side.upper()}    {run_id}     {pair['label_' + side]}"
        sub = (f"{pair_id}    /    {pair['engine']}    /    seed {cfg['seed']}    /    "
               f"f{n}   {n / 24:.3f} s    /    生成 {elapsed}")
        if any(c in main + sub for c in ("'", ':', '[', ']', ';', '\\')):
            raise ValueError('Unexpected character in label')
        line = (f"[{j}:v]trim=start_frame={n}:end_frame={n+1},setpts=PTS-STARTPTS,"
                f"format=rgb24,setsar=1,pad=1360:928:{x}:146:color=0x111A21,"
                f"drawbox=x={x+8}:y=25:w=7:h=96:color=0x{color}:t=fill,"
                f"drawtext=fontfile='{font}':expansion=none:text='{main}':"
                f"fontcolor=0x{color}:fontsize=44:x={x+36}:y=18,"
                f"drawtext=fontfile='{font}':expansion=none:text='{sub}':"
                f"fontcolor=0xD5DFE4:fontsize=30:x={x+36}:y=83[p{j}]")
        filters.append(line)
    filters.append('[p0][p1]hstack=shortest=1[out]')
    dest.parent.mkdir(parents=True, exist_ok=True)
    if dest.exists() and not overwrite:
        raise FileExistsError(f'Choose a new --out path: {dest}')
    enc = ['-q:v', '2', '-pix_fmt', 'yuvj444p'] if dest.suffix.lower() == '.jpg' else []
    subprocess.run(args + ['-filter_complex', ';'.join(filters), '-map', '[out]',
                           '-map_metadata', '-1', '-frames:v', '1', '-threads', '3',
                           *enc, str(dest)], check=True)


def main():
    pairs = read('pairs.json')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('pair', type=str.upper, choices=pairs)
    parser.add_argument('a', nargs='?', type=Path)
    parser.add_argument('b', nargs='?', type=Path)
    parser.add_argument('--font', help='Chinese font path')
    parser.add_argument('--out', type=Path, help='Destination PNG or JPG, must not exist')
    opts = parser.parse_args()
    if not shutil.which('ffmpeg') or not shutil.which('ffprobe'):
        parser.error('FFmpeg and ffprobe must be on PATH')
    if bool(opts.a) != bool(opts.b):
        parser.error('Supply both clips, or neither to use the included examples')
    p = pairs[opts.pair]
    src = [opts.a, opts.b] if opts.a else [ROOT / 'media/video' / (p[k]+'.mp4') for k in ('a', 'b')]
    if not all(x.is_file() for x in src):
        parser.error('Supply both source MP4s. Bundled pairs: P01, P07 and P19.')
    dest = opts.out or ROOT / 'local' / (opts.pair + '.png')
    if dest.suffix.lower() not in {'.jpg', '.png'}:
        parser.error('Use a .png or .jpg output')
    render(opts.pair, p, read('evidence.json')['runs'], src, dest, find_font(opts.font))
    print(dest)


if __name__ == '__main__':
    main()

