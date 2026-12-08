"""Render p{P}_pieces.json with overlays -> video only, then concat copy (preview) or keep pieces for finalize.py (final4k).
  python render.py P preview   -> 1280x720 h264 (p{P}_preview/, p{P}_preview_video.mp4)
  python render.py P final4k   -> 3840x2160 HEVC p6 cq 18 (p{P}_final4k/); plain gameplay pieces stay on the GPU (scale_cuda lanczos), RULES 2026-12-02
Resumable: finished pieces are skipped after a frame-count check. Adapted from the approved Ch.2 render.py (multi-file sources)."""
import json, os, subprocess, sys, hashlib
from concurrent.futures import ThreadPoolExecutor
SRC = json.load(open('sources.json')); FPS = 30; P, MODE = int(sys.argv[1]), sys.argv[2]
W, H = {'preview': (1280, 720), 'final4k': (3840, 2160)}[MODE]
DIR = f'p{P}_{MODE}'
ENC = (['-c:v', 'h264_nvenc', '-preset', 'p4', '-rc', 'vbr', '-cq', '26', '-b:v', '0', '-g', '60', '-pix_fmt', 'yuv420p'] if MODE == 'preview' else
       ['-c:v', 'hevc_nvenc', '-preset', 'p6', '-tune', 'hq', '-rc', 'vbr', '-cq', '18', '-b:v', '0', '-maxrate', '120M', '-bufsize', '240M', '-g', '60', '-bf', '3', '-profile:v', 'main'])
TAGS = ['-r', str(FPS), '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-color_range', 'tv']
PC = json.load(open(f'p{P}_pieces.json')); OV = json.load(open(f'p{P}_overlays.json'))['overlays']
def inp(p, a, d, k=None):
    if 'club' in p and k is None: return ['-ss', f"{a - p['club']:.6f}", '-t', f'{d + 0.2:.6f}', '-i', 'club_blur.mp4']
    return ['-ss', f'{a:.6f}', '-t', f'{d + 0.2:.6f}', '-i', SRC[p['k'] if k is None else k]]
def frames(path):
    r = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v', '-count_packets', '-show_entries', 'stream=nb_read_packets', '-of', 'csv=p=0', path], capture_output=True, text=True, encoding='utf-8', errors='replace')
    try: return int(r.stdout.strip())
    except ValueError: return -1
def ovs(p): return [o for o in OV if o['at'] < p['out'] + p['dur'] and o['at'] + o['len'] > p['out']]

def cmd(p, out):
    d, k, t0 = p['dur'], p['kind'], p['out']; nf = round(d * FPS); O = ovs(p)
    if MODE == 'final4k' and k == 'src' and not O:   # GPU path: decode -> scale_cuda lanczos -> NVENC, frames never leave the GPU
        return (['ffmpeg', '-hide_banner', '-v', 'error', '-y', '-hwaccel', 'cuda', '-hwaccel_output_format', 'cuda'] + inp(p, p['a'], d) +
                ['-vf', f'scale_cuda={W}:{H}:interp_algo=lanczos:format=yuv420p', '-an'] + ENC + TAGS + ['-frames:v', str(nf), out])
    sc = f'scale={W}:{H}:flags=lanczos,setsar=1,fps={FPS}'; ins = []
    if k == 'src': ins += ['-hwaccel', 'cuda'] + inp(p, p['a'], d); g = f'[0:v]{sc}[b0]'
    elif k == 'xf':
        ins += ['-hwaccel', 'cuda'] + inp(p, p['a'], d, p['k']) + ['-hwaccel', 'cuda'] + inp(p, p['a2'], d, p['k2'])
        g = f'[0:v]{sc}[x];[1:v]{sc}[y];[x][y]xfade=transition=fade:duration={d:.6f}:offset=0[b0]'
    else:   # still: sting backdrop / blurred end-screen backdrop
        ins += ['-hwaccel', 'cuda', '-ss', f"{p['at']:.6f}", '-t', '0.5', '-i', SRC[p['k']]]
        g = f"[0:v]{sc},trim=end_frame=1,{'gblur=sigma=30,eq=brightness=-0.12,' if p.get('blur') else ''}tpad=stop_mode=clone:stop_duration={d + 1:.3f}[b0]"
    n = {'src': 1, 'xf': 2, 'still': 1}[k]; last = 'b0'
    for o in O:
        skip = t0 - o['at']
        ins += (['-ss', f'{skip:.6f}'] if skip > 0 else ['-itsoffset', f'{-skip:.6f}']) + ['-i', f"gfx/{o['file']}.mov"]
        g += f';[{n}:v]scale={W}:{H}:flags=lanczos,format=yuva444p[o{n}];[{last}][o{n}]overlay=eof_action=pass:format=auto[b{n}]'
        last = f'b{n}'; n += 1
    g += f';[{last}]format=yuv420p[v]'
    return ['ffmpeg', '-hide_banner', '-v', 'error', '-y'] + ins + ['-filter_complex', g, '-map', '[v]', '-an'] + ENC + ['-pix_fmt', 'yuv420p'] + TAGS + ['-frames:v', str(nf), out]

def key(p):
    """content name: same source range + same overlays at the same offsets = same file, so a re-plan only renders what changed"""
    ov = [(o['file'], round(o['at'] - p['out'], 4), o['len'], os.path.getmtime(f"gfx/{o['file']}.mov")) for o in ovs(p)]   # re-rendered graphics re-render their pieces
    body = {k: v for k, v in p.items() if k not in ('id', 'out', 'note')}
    if 'club' in p: body['club_blur'] = os.path.getmtime('club_blur.mp4')
    return p['kind'] + '_' + hashlib.sha1(json.dumps([body, ov], sort_keys=True).encode()).hexdigest()[:14]
def one(p):
    out = f"{DIR}/{key(p)}.mp4"; want = round(p['dur'] * FPS)
    if os.path.exists(out) and frames(out) == want: return None
    r = subprocess.run(cmd(p, out + '.tmp.mp4'), capture_output=True, text=True, encoding='utf-8', errors='replace'); got = frames(out + '.tmp.mp4')
    if r.returncode or got != want: return f"FAIL {p['id']} rc={r.returncode} got={got} want={want} {r.stderr[-400:]}"
    os.replace(out + '.tmp.mp4', out); print('done', p['id'], flush=True)
os.makedirs(DIR, exist_ok=True)
with ThreadPoolExecutor(3) as ex:
    errs = [e for e in ex.map(one, sorted(PC, key=lambda p: -p['dur'])) if e]
if errs: print('\n'.join(errs), flush=True); sys.exit(1)
with open(f'{DIR}/list.txt', 'w') as f:
    for p in PC: f.write(f"file '{key(p)}.mp4'\n")
want = sum(round(p['dur'] * FPS) for p in PC)
if MODE == 'preview':
    subprocess.run(['ffmpeg', '-hide_banner', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', f'{DIR}/list.txt', '-c', 'copy', f'p{P}_preview_video.mp4'], check=True)
    got = frames(f'p{P}_preview_video.mp4'); print('VIDEO_DONE', got, 'frames, expected', want, flush=True); assert got == want
else: print('PIECES_DONE', want, 'frames', flush=True)
