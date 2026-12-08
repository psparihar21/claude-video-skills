import numpy as np, soundfile as sf, json
from scipy.ndimage import median_filter
body = json.load(open('body.json')); SPLIT = (3, 2343.5)
P = []
for k in range(5):
    x, sr = sf.read(f'game_{k}.wav', dtype='float32'); m = np.abs(x).max(1)
    hop = sr // 10; n = len(m) // hop; pk = 20 * np.log10(m[:n * hop].reshape(n, hop).max(1) + 1e-9)
    rms = 20 * np.log10(np.sqrt((x[:n * hop].mean(1).reshape(n, hop) ** 2).mean(1)) + 1e-9)
    base = median_filter(rms, 101)
    jump = rms - base
    for i in np.argsort(-jump):
        t = i / 10
        if jump[i] < 8: break
        if pk[i] < -16: continue
        if not any(kk == k and a + 1 <= t <= b - 1 for kk, a, b in body): continue
        if any(q[0] == k and abs(q[1] - t) < 20 for q in P): continue
        part = 1 if (k, t) < SPLIT else 2
        P.append((k, round(t, 1), round(float(jump[i]), 1), round(float(pk[i]), 1), part))
P.sort(key=lambda p: -p[2])
for part in (1, 2):
    L = [p for p in P if p[4] == part][:30]
    print('PART', part, len(L)); [print('  ', p[0], f'{int(p[1] // 60)}:{p[1] % 60:04.1f}', p[1], 'jump', p[2], 'peak', p[3]) for p in L]
json.dump(P, open('peaks.json', 'w'))

