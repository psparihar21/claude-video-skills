import numpy as np, json
hits = []
for k in range(5):
    T = np.memmap(f'thumb_{k}.rgb', np.uint8, 'r').reshape(-1, 90, 160, 3); n = len(T); band = np.zeros(n); tot = np.zeros(n)
    for a in range(0, n, 2000):
        f = np.asarray(T[a:a + 2000]).astype(np.int16); r, g, b = f[..., 0], f[..., 1], f[..., 2]
        m = (r > 150) & (b > 140) & (g < 145) & (r - g > 50) & (b - g > 45)
        band[a:a + 2000] = m[:, 33:54, 18:142].sum((1, 2)); tot[a:a + 2000] = m.sum((1, 2))
    flag = (band > 110) & (band / (tot + 1) > 0.75)
    i = 0
    while i < n:
        if flag[i]:
            j = i
            while j < n and flag[j - 0] if j < n else False: j += 1
            if j - i >= 2: hits.append([k, i / 2, j / 2, int(band[i:j].max())])
            i = j
        else: i += 1
f = lambda t: f"{int(t // 3600)}:{int(t % 3600 // 60):02d}:{t % 60:04.1f}"
for h in hits: print(h[0], f(h[1]), f(h[2]), h[3])
json.dump(hits, open('title_hits.json', 'w'))
