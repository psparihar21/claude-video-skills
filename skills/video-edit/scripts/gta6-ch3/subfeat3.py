"""subfeat3.py: relaxed subtitle detector (2026-12-07). Text pixel = >165 with a dark (<110) pixel within 2 px horizontally; rows 5-40 of the
band (both subtitle lines); centred (centre of mass within 120 px of the middle) and wider than 20 px; on in >= 2 of any 3 consecutive half-seconds."""
import numpy as np
from scipy.ndimage import minimum_filter
for k in range(5):
    B = np.memmap(f'band_{k}.raw', np.uint8, 'r').reshape(-1, 72, 560); n = len(B); raw = np.zeros(n)
    for a in range(0, n, 2000):
        f = np.asarray(B[a:a + 2000])[:, 5:41].astype(np.int16); mn = minimum_filter(f, size=(1, 1, 5)); t = (f > 165) & (mn < 110)
        col = t.sum(1); c = col.sum(1).astype(float); cx = (col * np.arange(560)).sum(1) / np.maximum(c, 1); wid = (col > 0).sum(1)
        raw[a:a + 2000] = c * (np.abs(cx - 280) < 120) * (wid > 20)
    on = raw > 25; s = on.astype(int); m3 = np.convolve(s, np.ones(3, int), 'same') >= 2
    np.save(f'sub_{k}.npy', np.where(m3 | on & np.roll(on, 1), np.maximum(raw, 26), 0))
    print(k, 'dialogue frac', round(float(m3.mean()), 3))
