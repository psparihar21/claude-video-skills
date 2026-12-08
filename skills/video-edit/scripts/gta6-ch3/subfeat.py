import numpy as np
from scipy.ndimage import minimum_filter
B = {k: np.memmap(f'band_{k}.raw', np.uint8, 'r').reshape(-1, 72, 560) for k in range(5)}
def feat(f):
    f = f.astype(np.int16); mn = minimum_filter(f, size=(1, 1, 5))
    txt = (f > 185) & (mn < 90)            # bright text pixel with a dark outline/shadow nearby
    rows = txt.sum(2)                       # text pixels per row
    return txt.sum((1, 2)), (rows > 6).sum(1)
for name, L in {'sub': [(1, 1290), (1, 1400), (2, 430), (2, 520), (2, 700), (2, 4300)], 'none': [(1, 300), (2, 1500), (3, 600), (4, 2500), (3, 5150), (4, 1500)]}.items():
    for k, t in L:
        i = int(t * 2); s, r = feat(np.asarray(B[k][i:i + 1])); print(name, k, t, int(s[0]), int(r[0]))
allv = []
for k in range(5):
    n = len(B[k]); S = np.zeros(n); R = np.zeros(n)
    for a in range(0, n, 2000): s, r = feat(np.asarray(B[k][a:a + 2000])); S[a:a + 2000] = s; R[a:a + 2000] = r
    np.save(f'subfeat_{k}.npy', np.stack([S, R])); allv.append(S)
allv = np.concatenate(allv); print('pct', np.percentile(allv, [25, 50, 75, 90]))
