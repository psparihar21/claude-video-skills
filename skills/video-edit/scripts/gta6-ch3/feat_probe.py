import numpy as np
T = {k: np.memmap(f'thumb_{k}.rgb', np.uint8, 'r').reshape(-1, 90, 160, 3) for k in range(5)}
def feats(f):
    f = f.astype(np.float32); r, g, b = f[..., 0], f[..., 1], f[..., 2]
    mx = f.max(2); mn = f.min(2); sat = (mx - mn) / (mx + 1)
    gray = f.mean(2)
    lap = np.abs(gray[1:-1, 1:-1] * 4 - gray[:-2, 1:-1] - gray[2:, 1:-1] - gray[1:-1, :-2] - gray[1:-1, 2:])
    right = lap[:, 50:].mean(); left = lap[:, :40].mean()
    cyan = ((b > r + 40) & (g > r + 30)).mean()                      # map water (day) / teal land (night)
    navy = ((b > r + 25) & (b > g + 15) & (mx < 140)).mean()          # night map base
    lp = gray[:, :42].mean(); rp = gray[:, 60:].mean()
    return [round(x, 3) for x in (right, left, cyan, navy, lp, rp, sat.mean())]
ex = {'map': [(1, 63), (1, 75), (1, 85), (2, 75), (2, 1680), (2, 2355), (3, 135), (3, 305), (3, 645), (3, 1370), (3, 1745), (3, 4490), (3, 4560), (4, 120), (4, 1290), (4, 4260), (4, 4350)],
      'pause': [(3, 2), (4, 6), (2, 1655), (1, 1880), (1, 1920), (2, 5240), (4, 4440)],
      'play': [(1, 300), (1, 900), (1, 2200), (2, 600), (2, 3000), (2, 4000), (3, 1000), (3, 2500), (3, 3300), (3, 6000), (3, 7000), (4, 500), (4, 1800), (4, 2500), (4, 3500), (2, 1440), (3, 7450)]}
print('right left cyan navy lpanel rest sat')
for c, L in ex.items():
    for k, t in L: print(c, k, t, feats(T[k][int(t * 2)]))
