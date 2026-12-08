import numpy as np, json
G = {k: np.memmap(f'gray_{k}.raw', np.uint8, 'r').reshape(-1, 180, 320) for k in range(5)}
def z(a):
    a = a.reshape(len(a), -1).astype(np.float32); a -= a.mean(1, keepdims=True); return a / (np.linalg.norm(a, axis=1, keepdims=True) + 1e-6)
ry, rx = slice(1, 13), slice(100, 220)
T = [z(np.asarray(G[3][i:i + 1])[:, ry, rx])[0] for i in (int(4068 * 2), int(3135 * 2))]
body = [tuple(x) for x in json.load(open('body.json'))]
f = lambda t: f"{int(t // 3600)}:{int(t % 3600 // 60):02d}:{t % 60:04.1f}"
for k in range(5):
    n = len(G[k]); sc = np.zeros(n, np.float32)
    for a in range(0, n, 2000): sc[a:a + 2000] = np.max([z(np.asarray(G[k][a:a + 2000])[:, ry, rx]) @ t for t in T], 0)
    E = np.load(f'env_{k}.npy'); au = np.full(n, -30.0); m = min(n, len(E)); au[:m] = E[:m]
    on = sc > 0.6; i = 0
    while i < n:
        if on[i]:
            j = i
            while j < n and on[j]: j += 1
            a, b = i / 2, j / 2
            med = float(np.median(au[i:j]))
            if b - a >= 1.0 and med < -46 and any(kk == k and x < b and a < y for kk, x, y in body): print(k, a, b, f(a), f(b), f'{b - a:.1f}s', round(med, 1))
            i = j
        else: i += 1

