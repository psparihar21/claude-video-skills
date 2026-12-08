"""Render every piece in pieces.json to pieces/<id>.mp4 (video only, identical HEVC settings), skipping pieces already done,
then concat with stream copy -> episode_video.mp4. Resumable: a crash only loses the piece in progress.
Decode: libdav1d (the GPU AV1 decoder corrupted frames in the proxy). Encode: hevc_nvenc CQ 19."""
import json, os, subprocess, sys
SRC = r"%USERPROFILE%\Videos\PS5 Recordings\PS5 2026-11-18 23-59-15.mp4"
T = r"%USERPROFILE%\Videos\pipeline\GTA6-Ep1\templates"
W, H, FPS = 2560, 1440, 30
ENC = ['-an', '-c:v', 'hevc_nvenc', '-preset', 'p5', '-tune', 'hq', '-rc', 'vbr', '-cq', '19', '-b:v', '0', '-maxrate', '60M', '-bufsize', '120M',
       '-g', '60', '-bf', '3', '-profile:v', 'main', '-pix_fmt', 'yuv420p', '-r', str(FPS),
       '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-color_range', 'tv']
def src(a, d): return ['-c:v', 'libdav1d', '-ss', f'{a:.6f}', '-t', f'{d:.6f}', '-i', SRC]
def frames(path):
    r = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v', '-count_packets', '-show_entries', 'stream=nb_read_packets', '-of', 'csv=p=0', path], capture_output=True, text=True)
    try: return int(r.stdout.strip())
    except ValueError: return -1

def cmd(p, out):
    d = p['dur']; k = p['kind']; base = ['ffmpeg', '-hide_banner', '-v', 'error', '-y']
    if k == 'src':
        return base + src(p['a'], d) + ['-vf', f'scale={W}:{H}:flags=lanczos,format=yuv420p'] + ENC + ['-frames:v', str(round(d * FPS)), out]
    if k == 'menu':   # centre of the blurred pause backdrop (no menu text), slow 1.00 -> 1.08 push-in
        vf = (f"crop=1360:765:720:330,scale=w='trunc({W}*(1+0.08*t/{d:.3f})/2)*2':h='trunc({H}*(1+0.08*t/{d:.3f})/2)*2':eval=frame:flags=bicubic,"
              f"crop={W}:{H}:(in_w-{W})/2:(in_h-{H})/2,format=yuv420p")
        return base + src(p['a'], d) + ['-vf', vf] + ENC + ['-frames:v', str(round(d * FPS)), out]
    if k == 'xf':
        return base + src(p['a'], d) + src(p['a2'], d) + ['-filter_complex',
               f'[0:v]settb=1/{FPS},fps={FPS}[x];[1:v]settb=1/{FPS},fps={FPS}[y];[x][y]xfade=transition=fade:duration={d:.6f}:offset=0,scale={W}:{H},format=yuv420p'] + ENC + ['-frames:v', str(round(d * FPS)), out]
    if k in ('intro', 'thanks'):
        ov = [f'{T}\\alpha\\sting.mov', f'{T}\\alpha\\title.mov'] if k == 'intro' else [f'{T}\\alpha\\thanks.mov']
        ins = src(p['a'], d)
        for i, o in enumerate(ov): ins += (['-itsoffset', '2.9'] if i == 1 else []) + ['-i', o]
        g = f'[0:v]scale={W}:{H}[b0];'
        for i in range(len(ov)): g += f'[{i+1}:v]scale={W}:{H}:flags=lanczos,format=yuva444p[o{i}];[b{i}][o{i}]overlay=eof_action=pass[b{i+1}];'
        g += f'[b{len(ov)}]format=yuv420p'
        return base + ins + ['-filter_complex', g] + ENC + ['-frames:v', str(round(d * FPS)), out]
    if k == 'endscreen':
        return base + ['-ss', f"{p['a']}", '-t', f'{d}', '-i', f'{T}\\outro.mp4', '-vf', f'scale={W}:{H},format=yuv420p'] + ENC + ['-frames:v', str(round(d * FPS)), out]
    raise ValueError(k)

WORKERS = 3   # one stream used ~50% of NVENC and 15% CPU; 3 parallel pieces fill both (CUDA cores stay idle: no torch here)

def one(p):
    out = f"pieces/{p['id']}.mp4"; want = round(p['dur'] * FPS)
    if os.path.exists(out) and frames(out) == want: return None
    r = subprocess.run(cmd(p, out + '.tmp.mp4'), capture_output=True, text=True)
    got = frames(out + '.tmp.mp4')
    if r.returncode or got != want: return f"FAIL {p['id']} {r.returncode} {got} {want} {r.stderr[-600:]}"
    os.replace(out + '.tmp.mp4', out); print(f"done {p['id']} {want}f", flush=True)

def main():
    from concurrent.futures import ThreadPoolExecutor
    P = json.load(open('pieces.json')); os.makedirs('pieces', exist_ok=True)
    with ThreadPoolExecutor(WORKERS) as ex:   # longest first so the workers finish together
        errs = [e for e in ex.map(one, sorted(P, key=lambda p: -p['dur'])) if e]
    if errs: print('\n'.join(errs), flush=True); sys.exit(1)
    with open('pieces/list.txt', 'w') as f:
        for p in P: f.write(f"file '{p['id']}.mp4'\n")
    subprocess.run(['ffmpeg', '-hide_banner', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', 'pieces/list.txt', '-c', 'copy', 'episode_video.mp4'], check=True)
    print('VIDEO_DONE', frames('episode_video.mp4'), 'frames, expected', sum(round(p['dur'] * FPS) for p in P), flush=True)

if __name__ == '__main__':
    main()
