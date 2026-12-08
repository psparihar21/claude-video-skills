"""Find verdict stamp windows in the 4K final: CONFIRMED (volt) / BUSTED (red) banner at x .55-.92, y .28-.52. -> stamps.json"""
import subprocess, json, numpy as np
SRC = r"%USERPROFILE%\Videos\pipeline\GTA6-Myths\UPLOAD\GTA6-Myths-final-4K.mp4"; W = r"%USERPROFILE%\Videos\pipeline\GTA6-Myths\work-shorts"
w, h, fps = 192, 108, 4
p = subprocess.Popen(["ffmpeg", "-nostdin", "-loglevel", "error", "-hwaccel", "cuda", "-hwaccel_output_format", "cuda", "-i", SRC,
     "-vf", f"fps={fps},scale_cuda={w}:{h},hwdownload,format=nv12,format=rgb24", "-f", "rawvideo", "-"], stdout=subprocess.PIPE)
n = w * h * 3; rows = []; i = 0
while True:
    b = p.stdout.read(n)
    if len(b) < n: break
    f = np.frombuffer(b, np.uint8).reshape(h, w, 3)[int(h * .28):int(h * .52), int(w * .55):int(w * .92)].astype(int)
    R, G, B = f[..., 0], f[..., 1], f[..., 2]
    volt = ((R > 170) & (G > 210) & (B < 120)).mean(); red = ((R > 190) & (G < 80) & (B < 90)).mean()
    rows.append((i / fps, round(float(volt), 3), round(float(red), 3))); i += 1
np.save(W + r"\stamp_scores.npy", np.array(rows))
ev = []; cur = None
for t, v, r in rows:
    k = 'C' if v > 0.12 else 'B' if r > 0.12 else None
    if k and (cur is None or cur['k'] != k or t - cur['b'] > 1): cur = dict(k=k, a=t, b=t); ev.append(cur)
    elif k: cur['b'] = t
json.dump([e for e in ev if e['b'] - e['a'] >= 0.5], open(W + r"\stamps.json", 'w'))
for e in ev:
    if e['b'] - e['a'] >= 0.5: print(e)
