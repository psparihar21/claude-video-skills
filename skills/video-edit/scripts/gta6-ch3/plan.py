"""plan.py -> body.json: kept source ranges [k, a, b] in story order, after removing cuts.json (auto) + manual cuts."""
import json
DUR = [1724.63, 2552.33, 5257.33, 7957.23, 4464.0]
CUT = [tuple(c[:3]) for c in json.load(open('cuts_auto.json'))]
# manual: session edges, the black after the first WASTED, the pause before the S3 map
START = {0: 1625.8, 1: 114.6, 2: 0.0, 3: 4.0, 4: 6.0}
END = {0: 1724.63, 1: 2552.33, 2: 5225.73, 3: 7934.0, 4: 4251.63}
CUT += [(2, 3867.6, 3873.3), (3, 7475.77, 7509.8)]
# found on the Part 2 join sheets (2026-12-07): pause tabs (Brief / JASON & LUCIA switch screen), short wheels and a grey frame right after a cut, two light-style maps the map template missed
CUT += [(3, 3126.2, 3150.7), (3, 4065.0, 4076.6), (3, 2939.0, 2951.4), (3, 6617.6, 6625.9), (4, 1216.1, 1222.2), (4, 3473.6, 3483.3), (4, 3274.5, 3293.3), (4, 3562.3, 3571.5), (1, 1587.4, 1590.4), (1, 251.3, 258.9), (2, 2017.9, 2025.9), (2, 2186.9, 2189.9), (3, 1455.4, 1458.1)]
# tightening (user, 2026-12-07: "too long ... remove the parts where I'm pausing or doing unnecessary things, keep story and conversations"):
# no-dialogue / no-action stretches >= 20 s keep 3 s at each end; reviewed by eye, story beats vetoed (apply_trims.py)
import os
if os.path.exists('trims_ok.json'): CUT += [tuple(t) for t in json.load(open('trims_ok.json'))]
# menus left at range edges after trimming (edge_fix.py) + two pause screens seen on the join sheets
if os.path.exists('edgecuts.json'): CUT += [tuple(t) for t in json.load(open('edgecuts.json'))]
if os.path.exists('edgecuts2.json'): CUT += [tuple(t) for t in json.load(open('edgecuts2.json'))]   # blurred overlay at an edge (edge_fix2.py)
CUT += [(1, 1880.0, 1960.0), (3, 7889.0, 7934.0), (3, 4397.9, 4400.6)]   # last: weapon wheel the templates miss (dark night layout)
CUT += [(3, 5620.75, 5626.7)]   # 2026-12-08: light-style pause map ("Meet the Veders") the map template missed; found by tabscan.py (tab bar), the only one left in either part
body = []
for k in range(5):
    cs = sorted([(a, b) for kk, a, b in CUT if kk == k and b > START[k] and a < END[k]])
    m = []
    for a, b in cs:
        if m and a - m[-1][1] < 3.0: m[-1][1] = max(m[-1][1], b)   # never leave an island under 3 s
        else: m.append([a, b])
    x = START[k]
    for a, b in m:
        if a > x + 0.05: body.append([k, round(x, 3), round(a, 3)])
        x = max(x, b)
    if END[k] > x: body.append([k, round(x, 3), END[k]])
json.dump(body, open('body.json', 'w'))
tot = sum(b - a for k, a, b in body); f = lambda t: f"{int(t // 3600)}:{int(t % 3600 // 60):02d}:{t % 60:04.1f}"
print(len(body), 'ranges, kept', f(tot))
acc = 0
for k in range(5):
    s = sum(b - a for kk, a, b in body if kk == k); print('file', k, 'kept', f(s), 'cumulative end', f(acc + s)); acc += s
