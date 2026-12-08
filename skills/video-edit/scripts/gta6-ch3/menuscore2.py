import numpy as np, json
G = {k: np.memmap(f'gray_{k}.raw', np.uint8, 'r').reshape(-1, 180, 320) for k in range(5)}
Z = dict(np.load('scores.npz')); E = {k: np.load(f'env_{k}.npy') for k in range(5)}
def z(a):
    a = a.reshape(len(a), -1).astype(np.float32); a -= a.mean(1, keepdims=True); return a / (np.linalg.norm(a, axis=1, keepdims=True) + 1e-6)
def score(name, ry, rx, ex):
    T = [z(np.asarray(G[k][int(t * 2):int(t * 2) + 1])[:, ry, rx])[0] for k, t in ex]
    for k in range(5):
        n = len(G[k]); sc = np.zeros(n, np.float32)
        for a in range(0, n, 2000):
            X = z(np.asarray(G[k][a:a + 2000])[:, ry, rx]); sc[a:a + 2000] = np.max([X @ t for t in T], 0)
        Z[f'{name}_{k}'] = sc
score('wheel', slice(16, 30), slice(110, 210), [(4, 3250), (3, 980), (0, 246)])       # WEAPONS | ITEMS tab header of the wheel
score('pmenu', slice(30, 106), slice(4, 86), [(3, 2), (4, 6.5)])
np.savez('scores.npz', **Z)
for nm, L in {'wheel': [(4, 3250), (3, 980), (0, 246), (4, 2965), (3, 1522)], 'pmenu': [(3, 2), (4, 6), (2, 5240), (3, 7935)]}.items():
    for k, t in L: print(nm, k, t, round(float(Z[f'{nm}_{k}'][int(t * 2)]), 2))
for nm in ['wheel', 'pmenu']:
    allv = np.concatenate([Z[f'{nm}_{k}'] for k in range(5)]); print(nm, 'frac>0.5', (allv > 0.5).mean().round(4), 'frac>0.7', (allv > 0.7).mean().round(4))
