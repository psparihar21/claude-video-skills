"""Render pieces.json with their overlays -> video only, then concat copy.
  python render.py preview   -> 1280x720 h264 (pieces_720/, preview_video.mp4)
  python render.py final     -> 2560x1440 HEVC CQ 19 (pieces_1440/, final_video.mp4)
Resumable (finished pieces are skipped after a frame-count check). Decode libdav1d (the GPU AV1 decoder corrupted frames before).
Overlays are the 4K alpha ProRes renders in gfx/, scaled down per piece; only overlays touching a piece enter its graph.
blur.json (optional): [{"a": out_s, "b": out_s, "box": [x, y, w, h] in 2560x1440 units}] -> strong box blur there (nudity rule)."""
import json, os, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
SRC = r"%USERPROFILE%\Videos\PS5 Recordings\PS5 2026-11-30 22-52-21.mp4"
FPS = 30; MODE = sys.argv[1]
W, H = (1280, 720) if MODE == 'preview' else (2560, 1440)
DIR = 'pieces_720' if MODE == 'preview' else 'pieces_1440'
OUT = 'preview_video.mp4' if MODE == 'preview' else 'final_video.mp4'
ENC = (['-c:v', 'h264_nvenc', '-preset', 'p4', '-rc', 'vbr', '-cq', '26', '-b:v', '0', '-g', '60', '-pix_fmt', 'yuv420p'] if MODE == 'preview' else
       ['-c:v', 'hevc_nvenc', '-preset', 'p5', '-tune', 'hq', '-rc', 'vbr', '-cq', '19', '-b:v', '0', '-maxrate', '60M', '-bufsize', '120M',
        '-g', '60', '-bf', '3', '-profile:v', 'main', '-pix_fmt', 'yuv420p'])
ENC = ['-an'] + ENC + ['-r', str(FPS), '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-color_range', 'tv']
P = json.load(open('pieces.json')); OV = json.load(open('overlays.json'))['overlays']
BLUR = json.load(open('blur.json')) if os.path.exists('blur.json') else []
def src(a, d): return ['-c:v', 'libdav1d', '-ss', f'{a:.6f}', '-t', f'{d + 0.2:.6f}', '-i', SRC]
def frames(path):
    r = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v', '-count_packets', '-show_entries', 'stream=nb_read_packets', '-of', 'csv=p=0', path], capture_output=True, text=True)
    try: return int(r.stdout.strip())
    except ValueError: return -1

def cmd(p, out):
    d, k, t0 = p['dur'], p['kind'], p['out']; nf = round(d * FPS)
    ins, g = [], ''
    sc = f'scale={W}:{H}:flags=lanczos,setsar=1,fps={FPS}'
    if k == 'src':
        ins += src(p['a'], d); g = f'[0:v]{sc}[b0]'
    elif k == 'xf':
        ins += src(p['a'], d) + src(p['a2'], d)
        g = f'[0:v]{sc}[x];[1:v]{sc}[y];[x][y]xfade=transition=fade:duration={d:.6f}:offset=0[b0]'
    elif k == 'still':
        ins += ['-c:v', 'libdav1d', '-ss', f"{p['at']:.6f}", '-t', '0.5', '-i', SRC]
        g = f"[0:v]{sc},trim=end_frame=1,{'gblur=sigma=30,eq=brightness=-0.12,' if p.get('blur') else ''}tpad=stop_mode=clone:stop_duration={d + 1:.3f}[b0]"
    elif k == 'hold':   # frozen frame before the black screen, slow 1.00 -> 1.06 push-in
        ins += ['-c:v', 'libdav1d', '-ss', f"{p['at']:.6f}", '-t', '0.5', '-i', SRC]
        g = (f"[0:v]{sc},trim=end_frame=1,tpad=stop_mode=clone:stop_duration={d + 1:.3f},"
             f"scale=w='trunc({W}*(1+0.06*t/{d:.3f})/2)*2':h='trunc({H}*(1+0.06*t/{d:.3f})/2)*2':eval=frame:flags=bicubic,crop={W}:{H}:(in_w-{W})/2:(in_h-{H})/2[b0]")
    elif k == 'replay':   # slow-motion replay of the seconds before a black screen, small REPLAY tag
        L = d * p['speed']; fs = round(H * 0.045)
        ins += src(p['ra'], L)
        g = (f"[0:v]{sc},setpts=(PTS-STARTPTS)/{p['speed']},fps={FPS},drawtext=fontfile='C\:/Windows/Fonts/arialbd.ttf':text='REPLAY':"
             f"fontsize={fs}:fontcolor=white:x={round(W * 0.03)}:y={round(H * 0.05)}:box=1:boxcolor=black@0.5:boxborderw={round(fs * 0.4)}[b0]")
    n = {'src': 1, 'xf': 2, 'still': 1, 'hold': 1, 'replay': 1}[k]
    last = 'b0'
    for o in OV:
        if o['at'] >= t0 + d or o['at'] + o['len'] <= t0: continue
        skip = t0 - o['at']
        ins += (['-ss', f'{skip:.6f}'] if skip > 0 else ['-itsoffset', f'{-skip:.6f}']) + ['-i', f"gfx/{o['file']}.mov"]
        g += f';[{n}:v]scale={W}:{H}:flags=lanczos,format=yuva444p[o{n}];[{last}][o{n}]overlay=eof_action=pass:format=auto[b{n}]'
        last = f'b{n}'; n += 1
    for i, bl in enumerate(BLUR):
        if bl['a'] >= t0 + d or bl['b'] <= t0: continue
        s = W / 2560; x, y, w, h = [int(v * s) // 2 * 2 for v in bl['box']]
        e = f"between(t,{bl['a'] - t0:.3f},{bl['b'] - t0:.3f})"
        g += f";[{last}]split[u{i}][v{i}];[v{i}]crop={w}:{h}:{x}:{y},boxblur=40:4[z{i}];[u{i}][z{i}]overlay={x}:{y}:enable='{e}'[k{i}]"; last = f'k{i}'
    g += f';[{last}]format=yuv420p[v]'
    return ['ffmpeg', '-hide_banner', '-v', 'error', '-y'] + ins + ['-filter_complex', g, '-map', '[v]'] + ENC + ['-frames:v', str(nf), out]

def one(p):
    out = f"{DIR}/{key(p)}.mp4"; want = round(p['dur'] * FPS)
    if os.path.exists(out) and frames(out) == want: return None
    r = subprocess.run(cmd(p, out + '.tmp.mp4'), capture_output=True, text=True); got = frames(out + '.tmp.mp4')
    if r.returncode or got != want: return f"FAIL {p['id']} rc={r.returncode} got={got} want={want} {r.stderr[-500:]}"
    os.replace(out + '.tmp.mp4', out); print('done', p['id'], flush=True)

import hashlib
def key(p):
    """content name: same source range + same overlays at the same offsets = same file, so a re-plan only renders what changed"""
    ov = [(o['file'], round(o['at'] - p['out'], 4), o['len']) for o in OV if o['at'] < p['out'] + p['dur'] and o['at'] + o['len'] > p['out']]
    bl = [(round(b['a'] - p['out'], 3), round(b['b'] - p['out'], 3), b['box']) for b in BLUR if b['a'] < p['out'] + p['dur'] and b['b'] > p['out']]
    body = {k: v for k, v in p.items() if k not in ('id', 'out', 'note', 'myth')}
    return p['kind'] + '_' + hashlib.sha1(json.dumps([body, ov, bl], sort_keys=True).encode()).hexdigest()[:14]
os.makedirs(DIR, exist_ok=True)
with ThreadPoolExecutor(3) as ex:
    errs = [e for e in ex.map(one, sorted(P, key=lambda p: -p['dur'])) if e]
if errs: print('\n'.join(errs), flush=True); sys.exit(1)
with open(f'{DIR}/list.txt', 'w') as f:
    for p in P: f.write(f"file '{key(p)}.mp4'\n")
subprocess.run(['ffmpeg', '-hide_banner', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', f'{DIR}/list.txt', '-c', 'copy', OUT], check=True)
got, want = frames(OUT), sum(round(p['dur'] * FPS) for p in P)
print('VIDEO_DONE', got, 'frames, expected', want, flush=True); assert got == want
