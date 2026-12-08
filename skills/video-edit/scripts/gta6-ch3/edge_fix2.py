"""edge_fix2.py [--write]: a range edge that opens/closes on a blurred overlay (weapon wheel of any layout, pause blur fading in/out)
is much softer than the gameplay further in. For every range start/end (not file 0: the CHAPTER III title), scan up to 6 s inward while
the frame's detail (hf, 2 fps) is under 60 % of the median detail 6-12 s in, or a wheel/menu template fires (> 0.45); move the edge
0.5 s past the last such frame - unless a subtitle sits in the frames being removed (never clip a line).
Ranges under 8 s with no dialogue that are mostly such frames (leftover islands between two trims) are dropped whole.
--write appends to edgecuts2.json (moving an edge can uncover the rest of the same overlay: run until it reports 0)."""
import json, sys, os, numpy as np
Z = np.load('scores.npz'); SUB = {k: np.load(f'sub_{k}.npy') for k in range(5)}
body = [tuple(x) for x in json.load(open('body.json'))]
cuts = []; f = lambda t: f"{int(t // 3600)}:{int(t % 3600 // 60):02d}:{t % 60:04.1f}"
for k, a, b in body:
    if k == 0: continue
    hf, wh, pm, sub = Z[f'hf_{k}'], Z[f'wheel_{k}'], Z[f'pmenu_{k}'], SUB[k]; n = len(hf)
    s, e = int(np.ceil(a * 2)), int(b * 2)
    if b - a < 8:   # short island: drop it when it is mostly overlay and has no dialogue
        ctx = np.median(np.concatenate([hf[max(0, s - 20):s], hf[min(n, e):min(n, e + 20)]]))
        seg = range(s, min(e, n)); bad = [i for i in seg if hf[i] < 0.6 * ctx or wh[i] > 0.45 or pm[i] > 0.45]
        if len(seg) and len(bad) >= 0.5 * len(seg) and not (sub[s:e] > 25).any(): cuts.append([k, a - 0.05, b + 0.05, 'island'])
        continue
    bad = lambda i, base: hf[i] < 0.6 * base or wh[i] > 0.45 or pm[i] > 0.45
    base = np.median(hf[s + 12:s + 24]); last = None
    for i in range(s, min(n, s + 12)):
        if bad(i, base): last = i
    if last is not None and not (sub[s:last + 1] > 25).any(): cuts.append([k, a - 0.05, last / 2 + 0.5, 'start'])
    base = np.median(hf[max(0, e - 24):e - 12]); last = None
    for i in range(e - 1, max(0, e - 13), -1):
        if i < n and bad(i, base): last = i
    if last is not None and not (sub[last:e] > 25).any(): cuts.append([k, last / 2 - 0.5, b + 0.05, 'end'])
for c in cuts: print(c[0], f(c[1]), f(c[2]), f'{c[2] - c[1]:.1f}s', c[3])
print(len(cuts), 'edge fixes', round(sum(c[2] - c[1] for c in cuts), 1), 's')
if '--write' in sys.argv:
    old = json.load(open('edgecuts2.json')) if os.path.exists('edgecuts2.json') else []
    json.dump(old + [c[:3] for c in cuts], open('edgecuts2.json', 'w'))
