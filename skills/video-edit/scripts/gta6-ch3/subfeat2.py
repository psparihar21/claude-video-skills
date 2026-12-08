import numpy as np
from scipy.ndimage import minimum_filter
B = {k: np.memmap(f'band_{k}.raw', np.uint8, 'r').reshape(-1, 72, 560) for k in range(5)}
def txt(f):
    f = f.astype(np.int16); mn = minimum_filter(f, size=(1, 1, 5)); return (f > 185) & (mn < 90)
def feat(T):
    st = T[:-1] & T[1:]                                  # text pixels unchanged over 0.5 s
    c = st.sum((1, 2)).astype(float); xs = np.arange(560)
    colsum = st.sum(1); cx = (colsum * xs).sum(1) / np.maximum(c, 1)
    w = (colsum > 0).sum(1)
    score = c * (np.abs(cx - 280) < 90) * (w > 25)
    return np.append(score, 0)
for name, L in {'sub': [(1, 1290), (1, 1400), (2, 430), (2, 520), (2, 700), (2, 4300)], 'none': [(1, 300), (2, 1500), (3, 600), (4, 2500), (3, 5150), (4, 1500)]}.items():
    for k, t in L:
        i = int(t * 2); print(name, k, t, feat(txt(np.asarray(B[k][i:i + 3])))[:2])
tot = 0; on = 0
for k in range(5):
    n = len(B[k]); S = np.zeros(n)
    for a in range(0, n, 2000):
        T = txt(np.asarray(B[k][a:min(n, a + 2001)])); f = feat(T); S[a:a + len(f) - (1 if a + 2001 <= n else 0)] = f[:len(S[a:a + 2000])]
    np.save(f'sub_{k}.npy', S); tot += n; on += (S > 25).sum()
print('frac with stable centred text', round(on / tot, 3))
