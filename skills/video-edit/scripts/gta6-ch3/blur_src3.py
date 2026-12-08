"""Burn the tracked nudity blur into the club part of the source, once, at 2560x1440: blur_src.json -> club_blur.mp4 (video only).
Each box (source seconds, 2560x1440 units) gets a mosaic + gaussian blur with a soft 24 px edge, strong enough that nothing is
readable at full size. render.py then cuts club pieces from this file. Run with %USERPROFILE%\\dev\\blur-env (opencv)."""
import json, subprocess, sys, numpy as np, cv2
SRC = json.load(open("sources.json"))[2]
W, H, FPS = 2560, 1440, 30
J = json.load(open('blur_src.json')); (_k, c0, c1), B = J['club'], J['boxes']
n = round((c1 - c0) * FPS); fb = W * H * 3
dec = subprocess.Popen(['ffmpeg', '-v', 'error', '-hwaccel', 'cuda', '-ss', f'{c0:.6f}', '-i', SRC, '-frames:v', str(n), '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], stdout=subprocess.PIPE, bufsize=fb * 2)
enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                        '-c:v', 'hevc_nvenc', '-preset', 'p5', '-tune', 'hq', '-rc', 'vbr', '-cq', '14', '-b:v', '0', '-g', '30', '-pix_fmt', 'yuv420p',
                        '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-color_range', 'tv', 'club_blur_v3.tmp.mp4'], stdin=subprocess.PIPE)
masks = {}
def mask(w, h, e=24):
    if (w, h) not in masks:
        m = np.zeros((h, w), np.float32); m[e:h - e, e:w - e] = 1
        masks[(w, h)] = cv2.GaussianBlur(m, (0, 0), e / 2)[:, :, None]
    return masks[(w, h)]
done = 0
for i in range(n):
    raw = dec.stdout.read(fb)
    if len(raw) < fb: break
    f = np.frombuffer(raw, np.uint8).reshape(H, W, 3).copy(); t = c0 + i / FPS
    for b in B:
        if not b['a'] <= t < b['b']: continue
        x, y, w, h = b['box']; w = min(w, W - x); h = min(h, H - y); r = f[y:y + h, x:x + w].astype(np.float32)
        c = max(28, round(max(w, h) / 12))   # cell grows with the box: a fixed cell left big close-ups recognisable (19:32 thong shot)
        s = cv2.resize(r, (max(1, -(-w // c)), max(1, -(-h // c))), interpolation=cv2.INTER_AREA)
        bl = cv2.GaussianBlur(cv2.resize(s, (w, h), interpolation=cv2.INTER_LINEAR), (0, 0), c / 2)
        m = mask(w, h); f[y:y + h, x:x + w] = (r * (1 - m) + bl * m).astype(np.uint8)
    enc.stdin.write(f.tobytes()); done += 1
    if i % 600 == 0: print('frame', i, '/', n, flush=True)
enc.stdin.close(); enc.wait(); dec.stdout.close(); dec.wait()
assert done == n and enc.returncode == 0, (done, n, enc.returncode)
import os; os.replace('club_blur_v3.tmp.mp4', 'club_blur_v3.mp4'); print('BLUR_DONE', done, 'frames', flush=True)



