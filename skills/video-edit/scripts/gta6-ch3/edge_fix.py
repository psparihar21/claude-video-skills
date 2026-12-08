"""edge_fix.py [--write]: after trimming, menus can sit right at a range edge or in a short island between two trims.
Edge rule: scan 3 s inward from every body range start/end (2 fps scores); while a frame is a menu, move the edge past it (+0.6 s).
Menu = weapon wheel (wheel > 0.5) | pause list (pmenu > 0.5) | map (map_icons > 0.5) | blurred quiet pause screen (hf < 2.2 and game audio < -45 dB).
Interior rule: pmenu or wheel >= 2.5 s, or blurred-quiet >= 4 s inside a range -> cut it whole (+-0.6 s). --write -> edgecuts.json (plan.py)."""
import json, sys, numpy as np
Z = np.load('scores.npz'); E = {k: np.load(f'env_{k}.npy') for k in range(5)}
body = [tuple(x) for x in json.load(open('body.json'))]
def menu(k):
    n = len(Z[f'hf_{k}']); au = np.full(n, -30.0); m = min(n, len(E[k])); au[:m] = E[k][:m]
    q = (Z[f'hf_{k}'] < 1.6) & (au < -52)
    return (Z[f'wheel_{k}'] > 0.6) | (Z[f'pmenu_{k}'] > 0.6) | (Z[f'map_icons_{k}'] > 0.5) | q, \
           (Z[f'wheel_{k}'] > 0.6) | (Z[f'pmenu_{k}'] > 0.6), q
M = {k: menu(k) for k in range(5)}
cuts = []; f = lambda t: f"{int(t // 3600)}:{int(t % 3600 // 60):02d}:{t % 60:04.1f}"
for k, a, b in body:
    if k == 0: continue   # the CHAPTER III title is black and quiet on purpose
    edge, strong, quiet = M[k]; n = len(edge)
    i = int(np.ceil(a * 2)); last = None
    while i < min(n, int(a * 2) + 7):
        if edge[i]: last = i
        i += 1
    if last is not None: cuts.append([k, a - 0.05, last / 2 + 0.6, 'start'])
    i = int(b * 2); last = None
    while i > max(0, int(b * 2) - 7):
        if i < n and edge[i]: last = i
        i -= 1
    if last is not None: cuts.append([k, last / 2 - 0.6, b + 0.05, 'end'])
    i = int(a * 2) + 7
    while i < min(n, int(b * 2) - 7):
        for arr, need, lab in ((strong, 5, 'menu'), (quiet, 12, 'pause-blur')):
            if arr[i]:
                j = i
                while j < n and arr[j]: j += 1
                if j - i >= need: cuts.append([k, i / 2 - 0.6, j / 2 + 0.6, lab]); i = j; break
        i += 1
for c in cuts: print(c[0], f(c[1]), f(c[2]), f'{c[2] - c[1]:.1f}s', c[3])
print(len(cuts), 'edge/interior cuts', round(sum(c[2] - c[1] for c in cuts), 1), 's')
if '--write' in sys.argv: json.dump([c[:3] for c in cuts], open('edgecuts.json', 'w'))
