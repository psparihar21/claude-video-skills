import numpy as np, json
Z = np.load('scores.npz'); out = []
def spans(flag, gap=2):
    w = []; i = 0; n = len(flag)
    while i < n:
        if flag[i]:
            j = i
            while j < n and flag[j]: j += 1
            if w and i - w[-1][1] <= gap: w[-1][1] = j
            else: w.append([i, j])
            i = j
        else: i += 1
    return w
for k in range(5):
    T = np.memmap(f'thumb_{k}.rgb', np.uint8, 'r').reshape(-1, 90, 160, 3); n = len(T); pur = np.zeros(n); grey = np.zeros(n, bool)
    for a in range(0, n, 3000):
        f = np.asarray(T[a:a + 3000]).astype(np.int16); r, g, b = f[..., 0], f[..., 1], f[..., 2]
        m = (r > 80) & (b > 90) & (r - g > 25) & (b - g > 25) & (g < 120)
        pur[a:a + 3000] = (m[:, :, :45].mean((1, 2)) + m[:, :, 115:].mean((1, 2))) / 2
        gr = f.reshape(len(f), -1, 3); sd = gr.std(1).mean(1); mu = gr.mean(1)
        grey[a:a + 3000] = (sd < 6) & (np.abs(mu[:, 0] - mu[:, 2]) < 12) & (mu.mean(1) > 25)
    for c, fl in (('switch', pur > 0.55), ('grey', grey), ('wheel', Z[f'wheel_{k}'][:n] > 0.6)):
        for a, b in spans(fl): out.append([k, a / 2, b / 2, c])
json.dump(out, open('extra_cand.json', 'w'))
f = lambda t: f"{int(t // 3600)}:{int(t % 3600 // 60):02d}:{t % 60:04.1f}"
body = json.load(open('body.json'))
for k, a, b, c in out:
    if c == 'wheel' and b - a >= 3: continue
    inb = any(kk == k and x <= a <= y for kk, x, y in body)
    if c != 'wheel' or True: print(k, f(a), f(b), f'{b - a:4.1f}', c, 'IN BODY' if inb else '')
