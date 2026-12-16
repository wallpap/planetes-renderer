"""Check the encoded Planetes master against its local audio; generate review sheets."""
import argparse
import hashlib
import json
import math
import subprocess
from fractions import Fraction
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent
FPS = 60
SR = 44100
FFMPEG = ['ffmpeg', '-v', 'error', '-xerror', '-nostdin']
PROBE = ['ffprobe', '-v', 'error']
SCENES = (1.617, 4.533, 8.217, 14.217, 21.133, 26.233, 34.783,
          40.217, 46.350, 61.317, 65.433, 74.317, 76.967, 80.867,
          86.200, 95.117, 100.283, 111.133, 124.817, 128.550, 135.717,
          145.133, 149.433, 155.517, 171.117, 176.633, 179.317, 192.783,
          206.717, 219.917, 226.750, 231.333, 249.017, 255.017, 258.967,
          264.117, 272.617, 281.567, 303.783, 316.467, 335.883, 348.617)
COMPARE = (7.483, 20.867, 34.067, 73.883, 83.117,
          127.617, 220.133, 231.117, 302.450, 336.767)


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def audio(path):
    buf = subprocess.check_output([*FFMPEG, '-i', str(path), '-map', '0:a:0',
                                   '-f', 'f32le', 'pipe:1'])
    return np.frombuffer(buf, '<f4').reshape(-1, 2)


def check_sound(original, video):
    ref, master = audio(original), audio(video)
    require(ref.shape == master.shape, f'Audio length mismatch: {ref.shape}, {master.shape}')
    # Use an asymmetric transient window at each cut. One sample is 23 us.
    lags = []
    for t in (1.35, 23.42, 41.69, 52., 62.19, 78.21, 119.41, 174.23, 203.15,
              241.84, 256.52, 284.01, 313.46, 335.5, 348.22):
        i = round(t*SR)
        for ch in (0, 1):
            a = ref[i:i+8192, ch]
            b = master[i-2048:i+8192+2048, ch]
            corr = np.correlate(b, a, 'valid')
            lags.append(int(corr.argmax())-2048)
    print(f'Audio: {len(ref)} samples/channel, {len(lags)} L/R checks, offsets {sorted(set(lags))}')
    require(max(map(abs, lags)) <= 1, 'Audio timing mismatch')
    return math.ceil(len(ref)*FPS/SR)


def check_movie(path, total):
    meta = json.loads(subprocess.check_output([*PROBE, '-show_streams', '-show_format',
                                               '-of', 'json', str(path)]))
    v, a = meta['streams']
    require((v['codec_name'], v['width'], v['height'], v['pix_fmt']) ==
            ('h264', 1920, 1080, 'yuv420p'), 'Unexpected video format')
    require(v.get('sample_aspect_ratio', '1:1') in ('1:1', 'N/A'),
            'Player would stretch non-square pixels')
    require(v.get('display_aspect_ratio', '16:9') in ('16:9', 'N/A'),
            'Unexpected display aspect ratio')
    require([v[k] for k in ('color_space', 'color_transfer', 'color_primaries',
                            'color_range')] == ['bt709']*3+['tv'], 'Incorrect color tags')
    require((a['codec_name'], int(a['sample_rate']), a['channels']) ==
            ('aac', SR, 2), 'Unexpected audio format')
    require(v['start_pts'] == a['start_pts'] == 0, 'Nonzero stream origin')
    require(0 <= float(v['duration'])-float(a['duration']) < 1/FPS,
            'Last video frame does not cover the audio tail')
    require(int(v['nb_frames']) == total and Fraction(v['avg_frame_rate']) == FPS,
            'Unexpected frame count/rate')
    raw = subprocess.check_output([*PROBE, '-select_streams', 'v:0', '-show_entries',
                                   'packet=pts', '-of', 'csv=p=0', str(path)])
    pts = np.sort(np.array(raw.splitlines(), dtype=np.int64))
    unit = Fraction(v['time_base'])
    require(len(pts) == total and np.array_equal(pts*unit.numerator*FPS,
            np.arange(total)*unit.denominator), 'Missing or duplicated video timestamps')
    print('Video:', total, 'frames', v['duration'], 's,', v['bit_rate'], 'bps, audio:',
          a['duration'], 's,', a['bit_rate'], 'bps, bytes:', path.stat().st_size, flush=True)
    print('Profile:', v['profile'], v['level']/10, 'SAR:', v.get('sample_aspect_ratio', 'default'),
          'DAR:', v.get('display_aspect_ratio', 'default'), 'audio:', a['profile'], flush=True)
    # Decode every frame. Exclude the intentional fades to/from silence.
    cmd = [*FFMPEG, '-i', str(path), '-map', '0:v:0', '-vf', 'scale=160:90:flags=area',
           '-pix_fmt', 'gray', '-fps_mode', 'passthrough', '-f', 'rawvideo', 'pipe:1']
    prev = None
    count = black = frozen = 0
    with subprocess.Popen(cmd, stdout=subprocess.PIPE) as proc:
        while buf := proc.stdout.read(160*90):
            require(len(buf) == 160*90, 'Partial frame')
            if 2.5*FPS <= count <= 354*FPS:
                black += int(np.frombuffer(buf, np.uint8).max() < 16)
                frozen += int(buf == prev)
            prev = buf
            count += 1
    print(f'Decoded: {count}, black: {black}, duplicate: {frozen}', flush=True)
    require(not proc.returncode and count == total and not black and not frozen,
            'Failed video decode or content validation')
    with path.open('rb') as f:
        print('SHA-256:', hashlib.file_digest(f, 'sha256').hexdigest(), flush=True)


def frame(path, t, width):
    height = width*9//16
    start = max(0., (round(t*FPS)-.1)/FPS)
    scale = f'scale={width}:{height}:flags=lanczos:in_color_matrix=bt709:in_range=tv:out_range=full'
    data = subprocess.check_output([*FFMPEG, '-ss', f'{start:.8f}', '-i', str(path),
                                    '-frames:v', '1', '-vf', scale,
                                    '-f', 'rawvideo', '-pix_fmt', 'rgb24', 'pipe:1'])
    return Image.frombytes('RGB', (width, height), data)


def sheet(video, out, before=None):
    moments = COMPARE if before else SCENES
    videos = [before, video] if before else [video]
    cols, w = (2, 832) if before else (3, 640)
    h = w*9//16
    rows = math.ceil(len(moments)*len(videos)/cols)
    canvas = Image.new('RGB', (cols*(w+6)+6, rows*(h+6)+6), '#070c13')
    draw = ImageDraw.Draw(canvas)
    font = ImageFont.load_default(size=19)
    for i,t in enumerate(moments):
        f = round(t*FPS)
        stamp = f'{f//3600:02}:{f//60%60:02}:{f%60:02}'
        for j,path in enumerate(videos):
            tile = i*len(videos)+j
            x, y = 6+tile%cols*(w+6), 6+tile//cols*(h+6)
            canvas.paste(frame(path, t, w), (x, y))
            title = (('V5   ' if not j else 'V6   ') if before else '')+stamp
            draw.text((x+14,y+11), title, font=font, fill='#e5f1ff', stroke_width=2,
                      stroke_fill='#071025')
    canvas.save(out, quality=95, subsampling=0)
    print(out, flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('video', type=Path, nargs='?', default=ROOT/'Planetes - EGOIST MV.mp4')
    parser.add_argument('--audio', type=Path, default=ROOT/'Planetes - EGOIST.mp3')
    parser.add_argument('--compare', type=Path, help='Earlier full-length MP4, for A/B review')
    parser.add_argument('--sheets', type=Path, help='Output folder for stills, if requested')
    args = parser.parse_args()
    check_movie(args.video, check_sound(args.audio, args.video))
    if args.sheets:
        args.sheets.mkdir(parents=True, exist_ok=True)
        sheet(args.video, args.sheets/'Planetes - Frames.jpg')
        if args.compare:
            sheet(args.video, args.sheets/'Planetes - Compare.jpg', args.compare)
