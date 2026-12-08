"""subruns.py P START END : dialogue lines (sub score > 25 runs, 2 fps) on the output timeline of part P between START and END (seconds)."""
import json, sys, numpy as np
P, S, E = int(sys.argv[1]), float(sys.argv[2]), float(sys.argv[3])
PC = [p for p in json.load(open(f'p{P}_pieces.json')) if p['kind'] == 'src' and not p.get('cold')]
SUB = {k: np.load(f'sub_{k}.npy') for k in range(5)}
f = lambda t: f"{int(t // 3600)}:{int(t % 3600 // 60):02d}:{t % 60:04.1f}"
on = []
for p in PC:
    if p['out'] + p['dur'] < S or p['out'] > E: continue
    for i in range(int(p['dur'] * 2)):
        t = p['out'] + i / 2; st = p['a'] + i / 2
        if S <= t <= E: on.append((round(t, 1), SUB[p['k']][min(int(st * 2), len(SUB[p['k']]) - 1)] > 25, p['k'], round(st, 1)))
on.sort(); run = None
for t, s, k, st in on + [(1e9, False, 0, 0)]:
    if s and run is None: run = (t, k, st)
    if not s and run is not None: print(f'line {f(run[0])} - {f(t)}  ({t - run[0]:.1f}s)  src {run[1]}:{run[2]}'); run = None
