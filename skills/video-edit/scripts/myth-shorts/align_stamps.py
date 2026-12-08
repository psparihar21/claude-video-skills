"""align_stamps.py -> stamp_align.json {key: [[final_from, offset], ...]}: OBS time = final time + offset, piecewise (a new entry
starts at an edit cut), around each myth's verdict, so the Short can take clean frames (no burned CONFIRMED/BUSTED stamp) from the
original recording under its own badge (user 2026-12-04: "showing confirmed and busted sticker twice ... just keep 1").
Aligns 1.6 s of voice before the stamp and 1.6 s after it. Halves agree -> one offset. Halves differ -> the long edit cut at the
verdict: the cut is placed where 0.2 s audio chunks switch from matching the first offset to matching the second."""
import json, sys; sys.path.insert(0, __import__("os").path.dirname(__file__))
import numpy as np
from plan import M
from render_short import W, STAMPS, ALIGN
from align import find, pcm, FINAL, SRC, SR
SRC0 = {14: 2682.7, 'S': 16149.0}  # from align_all.py (importing it would rerun its loop)
OUT = W / 'stamp_align.json'

def ncc(a, b):
    a, b = a - a.mean(), b - b.mean(); return float((a * b).sum() / (np.sqrt((a * a).sum() * (b * b).sum()) + 1e-9))

def cut_at(x0, x1, o1, o2):
    f = pcm(FINAL, x0, x1); g1 = pcm(SRC, x0 + o1, x1 + o1); g2 = pcm(SRC, x0 + o2, x1 + o2); n = int(0.2 * SR)
    m = min(len(f), len(g1), len(g2)) // n
    side = [ncc(f[i * n:(i + 1) * n], g2[i * n:(i + 1) * n]) > ncc(f[i * n:(i + 1) * n], g1[i * n:(i + 1) * n]) for i in range(m)]
    best = max(range(m + 1), key=lambda c: sum(not s for s in side[:c]) + sum(side[c:]))  # split that agrees with most chunks
    return x0 + best * 0.2, side

if __name__ == '__main__':
    out = {}
    starts = sorted(set([o for _, o in ALIGN.values()] + [SRC0[14], SRC0['S']]))
    for k, (_, _, v, rs) in M.items():
        if v is None: continue
        sa = next(e['a'] for e in STAMPS if any(a <= e['a'] < b for a, b in rs) and e.get('myth', k) == k)
        fa, oa = ALIGN.get(k, (rs[0][0], SRC0[14]))
        lo = oa + (sa - fa) - 10; hi = next((s for s in starts if s > oa + 1), oa + 3000) + 10
        t1, c1 = find(sa - 1.8, sa - 0.2, lo, hi, '0:a:0'); t2, c2 = find(sa + 0.2, sa + 1.8, lo, hi, '0:a:0')
        o1, o2 = t1 - (sa - 1.8), t2 - (sa + 0.2)
        if abs(o2 - o1) < 0.04 and min(c1, c2) >= 0.25: out[k] = [[round(sa - 1.8, 3), round(o1, 3)]]; note = 'one shot'
        elif min(c1, c2) >= 0.3:
            c, side = cut_at(sa - 1.8, sa + 1.8, o1, o2); out[k] = [[round(sa - 1.8, 3), round(o1, 3)], [round(c, 3), round(o2, 3)]]
            note = f"cut at {c:.2f} ({''.join('2' if s else '1' for s in side)})"
        else: note = 'FAIL'
        print(k, sa, f"r {c1:.2f}/{c2:.2f}", f"offsets {o1:.3f} {o2:.3f}", note, flush=True)
    json.dump(out, open(OUT, 'w'), indent=0)
