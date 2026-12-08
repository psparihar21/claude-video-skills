"""Build the ordered piece list for the long episode -> pieces.json.
Piece kinds: src (plain source range), menu (paused frame under speech: centre crop of the blurred backdrop, slow zoom),
xf (2-frame crossfade between two source ranges), intro (source + sting/title overlay), thanks (source + thanks overlay),
endscreen (15 s end screen from templates/outro.mp4). All times are snapped to the 30 fps frame grid."""
import json, numpy as np
FPS = 30; F = 1 / FPS
def q(t): return round(round(t * FPS) / FPS, 6)
P = json.load(open('plan.json')); keep = [[q(a), q(b)] for a, b in P['keep']]
vis = np.load('vis_scores.npy'); paused = vis[0] > 0.8            # 2 fps pause-menu score
INTRO = q(6.4); THANKS = q(3.5); XF = 2 * F
COLD = [(42.5, 47.6, 'countdown hits zero'), (645.6, 650.3, '"yaar iske baal... gajab"'), (4763.5, 4768.0, 'car slams the bridge'),
        (7648.0, 7651.5, 'police lights on the rooftop'), (651.0, 653.2, '"GTA 6 in the house"')]
pieces = []
for a, b, note in COLD: pieces.append({'kind': 'src', 'a': q(a), 'b': q(b), 'note': 'cold open: ' + note, 'cold': True})
keep[0][0] = max(keep[0][0], 0.0)
pieces.append({'kind': 'intro', 'a': keep[0][0], 'b': q(keep[0][0] + INTRO)})
keep[0][0] = q(keep[0][0] + INTRO)

def split_menu(a, b):
    """split [a,b] into src / menu runs (menu = pause frames, only exists where speech was kept over a pause)."""
    out, t = [], a
    i0, i1 = int(a * 2), int(np.ceil(b * 2))
    flags = paused[i0:i1]
    cur = None; start = a
    for k, f in enumerate(flags):
        tt = q(max(a, min(b, (i0 + k) / 2)))
        kind = 'menu' if f else 'src'
        if cur is None: cur = kind
        elif kind != cur:
            if tt - start >= 0.5: out.append([cur, start, tt]); start = tt
            cur = kind
    out.append([cur or 'src', start, b])
    # merge tiny runs into neighbours
    m = []
    for k, s, e in out:
        if m and (m[-1][0] == k or e - s < 0.5): m[-1][2] = e
        else: m.append([k, s, e])
    return m

n = len(keep)
for i, (a, b) in enumerate(keep):
    last = i == n - 1
    s = a if i == 0 else q(a + XF)
    e = q(b - THANKS) if last else q(b - XF)
    for k, x, y in split_menu(s, e):
        if k == 'menu' and y - x < 2: k = 'src'   # a sub-2 s pause blip stays as plain footage
        if y - x >= F: pieces.append({'kind': k, 'a': q(x), 'b': q(y)})
    if not last:
        pieces.append({'kind': 'xf', 'a': q(b - XF), 'b': b, 'a2': keep[i + 1][0], 'b2': q(keep[i + 1][0] + XF)})
    else:
        pieces.append({'kind': 'thanks', 'a': e, 'b': b})
pieces.append({'kind': 'endscreen', 'a': 3.5, 'b': 18.5})
for k, p in enumerate(pieces): p['id'] = f'{k:03d}_{p["kind"]}'; p['dur'] = round(p['b'] - p['a'], 6)
json.dump(pieces, open('pieces.json', 'w'), indent=0)
tot = sum(p['dur'] for p in pieces)
print(len(pieces), 'pieces', f'{tot/60:.2f} min', {k: sum(1 for p in pieces if p['kind'] == k) for k in set(p['kind'] for p in pieces)})
assert all(p['dur'] > 0 for p in pieces)
