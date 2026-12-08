import soundfile as sf, numpy as np, sys
for k in range(5):
    x, sr = sf.read(f'game_{k}.wav', dtype='float32'); m = x.mean(1); hop = sr // 2; n = len(m) // hop
    r = np.sqrt((m[:n * hop].reshape(n, hop) ** 2).mean(1)); db = 20 * np.log10(r + 1e-9); np.save(f'env_{k}.npy', db); print(k, n, 'halfsec', np.percentile(db, [1, 5, 25, 50, 90]).round(1))
db = np.load('env_1.npy')
for a, b in [(55, 95), (1565, 1590), (1870, 1940), (2000, 2040)]:
    print('S1', a, b, ' '.join(f'{v:.0f}' for v in db[a * 2:b * 2:2]))
