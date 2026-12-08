import numpy as np, json
G = {k: np.memmap(f'gray_{k}.raw', np.uint8, 'r').reshape(-1, 180, 320) for k in range(5)}
def z(a):
    a = a.reshape(len(a), -1).astype(np.float32); a -= a.mean(1, keepdims=True); return a / (np.linalg.norm(a, axis=1, keepdims=True) + 1e-6)
R = {'map_icons': (slice(20, 106), slice(8, 22)), 'map_hints': (slice(128, 176), slice(266, 312)), 'pause_list': (slice(30, 106), slice(4, 86)), 'pause_hints': (slice(162, 176), slice(220, 316))}
EX = {'map_icons': (1, 150), 'map_hints': (1, 150), 'pause_list': (3, 4), 'pause_hints': (3, 4)}
S = {}
for name, (ry, rx) in R.items():
    k0, i0 = EX[name]; t = z(np.asarray(G[k0][i0:i0 + 1])[:, ry, rx])[0]
    for k in range(5):
        n = len(G[k]); sc = np.zeros(n, np.float32)
        for a in range(0, n, 2000): sc[a:a + 2000] = z(np.asarray(G[k][a:a + 2000])[:, ry, rx]) @ t
        S[(name, k)] = sc
# flat / black: whole-frame std and HF
for k in range(5):
    n = len(G[k]); sd = np.zeros(n, np.float32); hf = np.zeros(n, np.float32)
    for a in range(0, n, 2000):
        g = np.asarray(G[k][a:a + 2000]).astype(np.float32); sd[a:a + 2000] = g.reshape(len(g), -1).std(1)
        hf[a:a + 2000] = np.abs(np.diff(g, axis=2)).mean((1, 2))
    S[('std', k)] = sd; S[('hf', k)] = hf
np.savez('scores.npz', **{f'{a}_{k}': v for (a, k), v in S.items()})
lab = {'map': [(1, 63), (1, 75), (1, 85), (2, 75), (2, 1680), (2, 2355), (3, 135), (3, 305), (3, 645), (3, 1370), (3, 1745), (3, 4490), (3, 4560), (4, 120), (4, 1290), (4, 4260), (4, 4350)],
       'pause': [(3, 2), (4, 6), (2, 1655), (1, 1880), (1, 1920), (2, 5240), (4, 4440)]}
for c, L in lab.items():
    for k, t in L: i = int(t * 2); print(c, k, t, ' '.join(f"{nm}={S[(nm, k)][i]:.2f}" for nm in ['map_icons', 'map_hints', 'pause_list', 'pause_hints', 'std', 'hf']))
for nm in ['map_icons', 'map_hints', 'pause_list', 'pause_hints']:
    allv = np.concatenate([S[(nm, k)] for k in range(5)]); print(nm, 'frac>0.5', (allv > 0.5).mean().round(4), 'frac>0.7', (allv > 0.7).mean().round(4), 'pct', np.percentile(allv, [50, 90, 99]).round(2))
