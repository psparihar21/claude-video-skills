"""tabscan.py : pause-menu tab bar ('L1 JASON & LUCIA  MAP  BRIEF  PROGRESS  R1', top band of every pause screen, any map style)
by correlation of the horizontal-gradient pattern with the leftover found on 2026-12-08 (file 3, 5622.3 s). Lists hits inside the kept timeline of both parts."""
import json, numpy as np
f = lambda t: f"{int(t // 3600)}:{int(t % 3600 // 60):02d}:{t % 60:04.1f}"
def band(a): b = a[..., 3:17, 95:228].astype(np.float32); return np.abs(np.diff(b, axis=-1))
g3 = np.memmap('gray_3.raw', np.uint8, 'r').reshape(-1, 180, 320); T = band(g3[int(5622.3 * 2)]); T = (T - T.mean()) / T.std()
S = {}
for k in range(5):
    g = np.memmap(f'gray_{k}.raw', np.uint8, 'r').reshape(-1, 180, 320); out = np.zeros(len(g), np.float32)
    for s in range(0, len(g), 4000):
        B = band(g[s:s + 4000]); m = B.mean(axis=(1, 2), keepdims=True); sd = B.std(axis=(1, 2), keepdims=True) + 1e-6
        out[s:s + 4000] = ((B - m) / sd * T).mean(axis=(1, 2))
    S[k] = out
np.savez('tabscore.npz', **{f'tab_{k}': S[k] for k in S})
for P in (1, 2):
    PC = [p for p in json.load(open(f'p{P}_pieces.json')) if p['kind'] == 'src' and not p.get('cold')]
    hits = []
    for p in PC:
        k = p['k']; a0 = int(np.ceil(p['a'] * 2)); a1 = int((p['a'] + p['dur']) * 2)
        for i in range(a0, min(a1, len(S[k]))):
            if S[k][i] > 0.45: hits.append((p['out'] + i / 2 - p['a'], k, i / 2, float(S[k][i])))
    runs = []
    for h in hits:
        if runs and h[0] - runs[-1][-1][0] <= 1.0: runs[-1].append(h)
        else: runs.append([h])
    print(f'Part {P}: {len(runs)} runs')
    for r in runs: print(f'  {f(r[0][0])} - {f(r[-1][0] + 0.5)}  src {r[0][1]}:{r[0][2]:.1f}-{r[-1][2] + 0.5:.1f}  max {max(x[3] for x in r):.2f}')
for k in range(5): print(k, 'score pct 50/99/99.9', np.percentile(S[k], [50, 99, 99.9]).round(2))
