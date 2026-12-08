"""align_all.py -> align.json {key: [final time, OBS time]} for every myth whose first piece carries the long video's burned card
(cards.json > 0). Search window = the myth's first source range in the long edit's myth_plan.py (-15 s .. +90 s).
A match needs both halves of the 4 s window to agree (no cut inside) and r >= 0.3; failures are printed and left out (render asserts)."""
import json, sys; sys.path.insert(0, __import__("os").path.dirname(__file__))
from plan import M
from render_short import clean, W, CARDS
from align import find
SRC0 = {1: 45.2, 2: 164.6, 3: 253.9, 4: 363.7, 5: 538.3, 6: 959.7, 7: 1165.8, 8: 1257.1, 9: 1895.7, 10: 2130.0, 11: 2268.4, 12: 2369.65,
        13: 2470.4, 14: 2682.7, 15: 4113.7, 16: 4438.3, 17: 5354.4, 18: 5544.5, 19: 5717.3, 20: 5875.2, 21: 6274.7, 22: 6440.0, 23: 6710.7,
        24: 7486.0, 25: 8037.6, 26: 8481.0, 27: 8541.8, 28: 8770.3, 29: 9089.9, 30: 10239.6, 31: 10756.6, 32: 10943.2, 33: 12473.3,
        34: 12950.7, 35: 12991.35, 36: 13858.85, 37: 14201.0, 38: 14307.7, 'B': 8728.5, 'S': 16149.0}  # long edit myth_plan.py, first range
out = json.load(open(W / 'align.json')) if (W / 'align.json').exists() else {}
for k, (_, _, _, rs) in M.items():
    if not CARDS.get(k) or k in out: continue
    a = clean(rs)[0][0]; s0 = SRC0[k if k in ('B', 'S') else int(k[1:])]
    t1, c1 = find(a, a + 2, s0 - 15, s0 + 90, '0:a:0'); t2, c2 = find(a + 2, a + 4, s0 - 15, s0 + 90, '0:a:0')
    ok = abs((t2 - t1) - 2) < 0.04 and min(c1, c2) >= 0.3
    print(k, a, f"{t1:.3f}", f"r {c1:.2f}/{c2:.2f}", f"diff {(t2 - t1) - 2:+.3f}", 'OK' if ok else 'FAIL')
    if ok: out[k] = [a, round(t1, 3)]
json.dump(out, open(W / 'align.json', 'w'), indent=0)
