import numpy as np, soundfile as sf, json
body = json.load(open('body.json')); SPLIT = (3, 2343.5); C = []
for k in range(5):
    x, sr = sf.read(f'game_{k}.wav', dtype='float32'); m = np.abs(x).max(1); h = sr // 100; n = len(m) // h
    p10 = m[:n * h].reshape(n, h).max(1)                                     # 10 ms peaks
    loud = p10 > 0.35; onset = loud[1:] & ~loud[:-1]                          # sharp loud onsets (shots, hits)
    on = np.concatenate([[0], onset]).astype(float)
    S = int(len(on) // 100); dens = on[:S * 100].reshape(S, 100).sum(1)     # onsets per second
    T = np.memmap(f'thumb_{k}.rgb', np.uint8, 'r').reshape(-1, 90, 160, 3)
    br = np.array([np.asarray(T[i:i + 4000]).mean((1, 2, 3)) for i in range(0, len(T), 4000)], dtype=object); br = np.concatenate(br).astype(float)
    flash = np.zeros(S)
    for s in range(S):
        a, b = 2 * s, min(len(br) - 1, 2 * s + 3)
        if b > a: flash[s] = max(0, br[a:b + 1].max() - br[max(0, a - 4):a + 1].min())
    score = dens * 1.0 + np.minimum(flash, 60) / 10
    win = np.convolve(score, np.ones(4), 'same')
    for s in np.argsort(-win)[:400]:
        t = float(s)
        if not any(kk == k and a + 2 <= t <= b - 3 for kk, a, b in body): continue
        if any(c[0] == k and abs(c[1] - t) < 30 for c in C): continue
        C.append((k, t, round(float(win[s]), 1), int(dens[max(0, s - 2):s + 3].sum()), round(float(flash[max(0, s - 2):s + 3].max()), 1), 1 if (k, t) < SPLIT else 2))
C.sort(key=lambda c: -c[2])
for part in (1, 2):
    L = [c for c in C if c[5] == part][:24]; print('PART', part)
    for c in L: print('  ', c[0], f'{int(c[1] // 60)}:{c[1] % 60:04.1f}', 'score', c[2], 'onsets', c[3], 'flash', c[4])
json.dump(C, open('action.json', 'w'))
