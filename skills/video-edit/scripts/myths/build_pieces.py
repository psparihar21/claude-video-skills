"""timeline.json -> pieces.json + overlays.json on the final output clock.
Order: cold-open hook (4 action clips) -> 2.9 s brand sting on a frozen frame -> body (myths, 2-frame crossfade at every join)
-> 15 s end screen. Overlays: shape transition centred on each myth start, MYTH card 0.25 s after it, verdict stamp on the
verdict line (never on top of the card), subscribe click on the sign-off line."""
import json
FPS = 30; F = 1 / FPS; XF = 2 * F
def q(t): return round(round(t * FPS) / FPS, 6)
T = json.load(open('timeline.json')); body = T['body']
import os
BLACK = json.load(open('black_src.json')) if os.path.exists('black_src.json') else []
def black_start(x):
    """start of the whole black stretch containing x (black spans less than 1 s apart count as one), minus the 0.15 s margin"""
    st = None
    for a, b in sorted(BLACK):
        if st is None or a - prev > 1.0: st = a
        prev = b
        if a - 0.01 <= x <= b + 0.01: return st - 0.15
    return x
HOOK = [(2173.6, 2175.6, 'gas station explodes'), (10832.2, 10834.2, 'fire-truck cannon hits a van'),
        (13873.9, 13875.6, 'forest fire explosion'), (14251.0, 14253.4, 'penthouse jump -> WASTED')]
STING, END = 2.9, 15.0
SUB_SRC = 16424.4   # "please subscribe my channel Pushpstation"
pieces, t = [], 0.0
def add(p):
    global t
    p['dur'] = round(p['b'] - p['a'], 6) if 'dur' not in p else p['dur']; p['out'] = q(t); pieces.append(p); t = q(t + p['dur'])
for a, b, note in HOOK: add({'kind': 'src', 'a': q(a), 'b': q(b), 'cold': True, 'note': 'hook: ' + note})
add({'kind': 'still', 'at': body[0]['a'], 'dur': STING, 'a': 0, 'b': STING, 'note': 'brand sting'})
seg_out = []   # output time where each body segment's first source frame plays (inside the crossfade for j > 0)
n = len(body)
for j, s in enumerate(body):
    a, b = s['a'], s['b']
    lo = a if j == 0 else q(a + XF); hi = b if j == n - 1 else q(b - XF)
    seg_out.append(q(t - (0 if j == 0 else XF)))
    cuts = sorted([max(lo, q(x0)), min(hi, q(x1))] for x0, x1 in BLACK if x1 > lo and x0 < hi)
    cuts = [[x0, x1] for x0, x1 in cuts if x1 - x0 >= 0.5]
    for i in range(len(cuts)):                       # slivers under 0.5 s next to a hold are frozen too (no flicker)
        if cuts[i][0] - (cuts[i - 1][1] if i else lo) < 0.5: cuts[i][0] = cuts[i - 1][1] if i else lo
    if cuts and hi - cuts[-1][1] < 0.5: cuts[-1][1] = hi
    t0 = lo
    for x0, x1 in cuts:
        if x0 - t0 >= F: add({'kind': 'src', 'a': t0, 'b': x0, 'myth': s['myth']})
        # r5 (user: "don't freeze the frame where I'm still speaking"): slow-motion replay of the moment before the black screen
        rs = q(max(0, black_start(x0) - 0.9)); d = x1 - x0; L = q(d * (0.5 if d >= 2 else 0.75)); ra = q(rs - L)
        if pieces[-1]['kind'] == 'replay':   # back-to-back holds: carry on the same replay instead of starting inside the black
            pr = pieces[-1]; ra = q(pr['ra'] + pr['dur'] * pr['speed'])
        add({'kind': 'replay', 'a': x0, 'b': x1, 'ra': ra, 'speed': round(L / d, 4), 'myth': s['myth'], 'note': 'talk over black: slow-mo replay'})
        t0 = x1
    if hi - t0 >= F: add({'kind': 'src', 'a': t0, 'b': hi, 'myth': s['myth']})
    if j < n - 1: add({'kind': 'xf', 'a': hi, 'b': b, 'a2': body[j + 1]['a'], 'b2': q(body[j + 1]['a'] + XF)})
END_AT = t
add({'kind': 'still', 'at': q(body[-1]['b'] - F), 'dur': END, 'a': 0, 'b': END, 'blur': True, 'note': 'end screen'})

def src2out(x):
    for j, s in enumerate(body):
        if s['a'] <= x < s['b'] + 1e-6: return q(seg_out[j] + x - s['a'])
    raise ValueError(x)
def oldout2out(v):   # timeline.json clock (no hook, no crossfade loss) -> final clock
    for j, s in enumerate(body):
        if s['out'] <= v < s['out'] + (s['b'] - s['a']) + 1e-6: return q(seg_out[j] + v - s['out'])
    raise ValueError(v)
shapes = ['triangle', 'circle', 'cross', 'square']; ov = [{'file': 'intro', 'at': pieces[len(HOOK)]['out'], 'len': STING, 'sfx': 'intro_long', 'full': True}]
k = 0; marks = []
for m in T['marks']:
    if m['num'] in (0, 100): continue
    j = next(i for i, s in enumerate(body) if s['myth'] == m['num']); mo = seg_out[j]
    ov.append({'file': f'trans_{shapes[k % 4]}', 'at': q(mo - 0.46), 'len': 1.0, 'sfx': 'transition'}); k += 1
    ov.append({'file': f"card_{m['num']}", 'at': q(mo + 0.25), 'len': 3.4})
    vo = None
    if m['verdict_out'] is not None:
        vo = max(oldout2out(m['verdict_out']), q(mo + 3.8)); ov.append({'file': f"verdict_{m['verdict']}", 'at': vo, 'len': 2.4, 'sfx': 'stamp'})
    marks.append({'num': m['num'], 'name': m['name'], 'verdict': m['verdict'], 'out': mo, 'verdict_out': vo})
ov.append({'file': 'subscribe', 'at': src2out(SUB_SRC), 'len': 3.4, 'sfx': 'subscribe'})
ov.append({'file': 'supra_card', 'at': src2out(16204.4), 'len': 6.5, 'sfx': 'transition'})   # r5: "main uski photos yahan add kar dunga"
ov.append({'file': 'outro', 'at': END_AT, 'len': END, 'sfx': 'outro_long', 'full': True})
for i, p in enumerate(pieces): p['id'] = f"{i:04d}_{p['kind']}"
json.dump(pieces, open('pieces.json', 'w'), indent=0); json.dump({'overlays': ov, 'marks': marks, 'dur': t}, open('overlays.json', 'w'), indent=0)
# self-checks: pieces tile the clock exactly, every overlay sits inside the video, no stamp starts while a card is up
assert all(abs(pieces[i]['out'] + pieces[i]['dur'] - pieces[i + 1]['out']) < 1e-4 for i in range(len(pieces) - 1))
assert all(0 <= o['at'] and o['at'] + o['len'] <= t + 1e-4 for o in ov), [o for o in ov if o['at'] + o['len'] > t]
cards = [(o['at'], o['at'] + o['len']) for o in ov if o['file'].startswith('card_')]
assert not any(a <= o['at'] < b for o in ov if o['file'].startswith('verdict') for a, b in cards)
print(len(pieces), 'pieces', f'{t/60:.2f} min', len(ov), 'overlays')
