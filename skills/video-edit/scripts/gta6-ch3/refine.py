"""refine.py: frame-accurate edges (30 fps, 320x180 gray from the proxy) for the confirmed spans -> cuts.json [k, a_cut, b_cut, cls].
map/pause/wheel: cut from 0.4 s before the first detected frame to 0.9 s after the last (blur fades gone).
flat: cut the inside, leaving 0.25 s of the black at each side so the game's own fades still read."""
import json, subprocess, numpy as np
G2 = {k: np.memmap(f'gray_{k}.raw', np.uint8, 'r').reshape(-1, 180, 320) for k in range(5)}
def z(a):
    a = a.reshape(len(a), -1).astype(np.float32); a -= a.mean(1, keepdims=True); return a / (np.linalg.norm(a, axis=1, keepdims=True) + 1e-6)
R = {'map': ((slice(20, 106), slice(8, 22)), [(1, 150)]), 'pause': ((slice(30, 106), slice(4, 86)), [(3, 4), (3, 15870)]),
     'wheel': ((slice(16, 30), slice(110, 210)), [(4, 6500), (3, 1960), (0, 492)])}
T = {c: [z(np.asarray(G2[k][i:i + 1])[:, ry, rx])[0] for k, i in ex] for c, ((ry, rx), ex) in R.items()}
DUR = [1724.63, 2552.33, 5257.33, 7957.23, 4464.0]
def frames(k, a, b):
    a = max(0.0, a); r = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{a:.3f}', '-t', f'{b - a:.3f}', '-i', f'proxy_{k}.mp4', '-vf', 'scale=320:180:flags=area,format=gray', '-f', 'rawvideo', '-'], capture_output=True).stdout
    return a, np.frombuffer(r, np.uint8).reshape(-1, 180, 320)
C = json.load(open('confirmed.json')); out = []
for k, a, b, cls in C:
    t0, F = frames(k, a - 3, b + 3); on = np.zeros(len(F), bool)
    for c in cls.split('+'):
        if c == 'flat':
            g = F.astype(np.float32); on |= (g.reshape(len(g), -1).std(1) < 9) & (np.abs(np.diff(g, axis=2)).mean((1, 2)) < 1.0)
        else:
            (ry, rx), _ = R[c]; X = z(F[:, ry, rx]); on |= np.max([X @ t for t in T[c]], 0) > (0.5 if c == 'map' else 0.6)
    idx = np.flatnonzero(on)
    if not len(idx): print('NOTHING', k, a, b, cls); continue
    fa, fb = t0 + idx[0] / 30, t0 + (idx[-1] + 1) / 30
    if cls == 'flat': ca, cb = fa + 0.25, fb - 0.25
    else: ca, cb = fa - 0.4, fb + 0.9
    out.append([k, round(max(0, ca), 3), round(min(DUR[k], cb), 3), cls]); print(k, round(a, 1), round(b, 1), cls, '->', round(ca, 2), round(cb, 2), f'({cb - ca:.1f} s)')
json.dump(out, open('cuts_auto.json', 'w'))
