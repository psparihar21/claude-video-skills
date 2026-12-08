"""GTA 6 Chapter 3 (my own playthrough), Part 1 / Part 2 -> p{P}_pieces.json, p{P}_overlays.json, p{P}_blur.json, gfx/jobs.json.
Story episode: whole chapter kept (body.json from plan.py: only maps, pause menus, long weapon wheels, black after WASTED, boot / rest screens cut).
Order: cold open (3 action clips) -> 2.9 s brand sting -> body (crossfade at each join) -> 15 s end screen.
Adapted from the approved Ch.2 build (GTA6 2026-12-03 ... pipeline/work/scripts/build.py): pieces carry a source index k.
Usage: python build.py   (writes both parts)"""
import json
FPS = 30; F = 1 / FPS
def q(t): return round(round(t * FPS) / FPS, 6)
BODY_ALL = [tuple(x) for x in json.load(open('body.json'))]
TRIMS = [tuple(t) for t in json.load(open('trims_ok.json'))] if __import__('os').path.exists('trims_ok.json') else []
SPLIT = (3, 2344.0)                      # Part 1 ends as Lucia meets Jason after selling the jewelry to Yasmani
STING, END = 2.9, 15.0
CLUB = (2, 2725.0, 2806.0)               # Jack of Hearts: rendered from club_blur.mp4 (blur_src.py)
LIGHT_JOIN = {(0, 1): 15, (2, 3): 10, (3, 4): 15, (1, 2): 10}   # file joins: dissolve frames (day/night jumps, the 13 s gap inside a cutscene)
PARTS = {
 1: dict(hook=[(2, 1862.4, 1865.0, 'car rolls off the highway'), (2, 2104.0, 2106.0, 'night street race'), (2, 3861.2, 3864.0, 'shot down -> WASTED')],
         ch=[(0, 1625.8, 'JASON & LUCIA', 'Chapter III begins'), (1, 114.6, 'JASON', "Go see Dre'Quan"), (1, 1290.0, 'JASON', 'Take the money'),
             (1, 1635.0, 'JASON & LUCIA', 'Morning at home'), (1, 2055.0, 'JASON & LUCIA', 'Statue appraisal'), (2, 380.0, 'LUCIA', 'Coffee with mom'),
             (2, 690.0, 'LUCIA', "Mom's open house"), (2, 2020.0, 'LUCIA', 'Shoreline street race'), (2, 2450.0, 'JASON', 'Talk to Boobie'),
             (2, 3180.0, 'JASON', 'Jet ski at night'), (2, 4780.0, 'JASON & LUCIA', 'Back home'), (3, 4.0, 'LUCIA', "Yasmani's jewelry jobs"),
             (3, 1950.0, 'LUCIA', 'Jewelry store hit'), (3, 2290.0, 'LUCIA', 'Selling to Yasmani')],
         sub=(3, 2318.0), done=(3, 2337.5, 'TO BE CONTINUED', 'PART 2', 'Chapter 3 continues'), end_still=(3, 2410.0),
         hook_card=('CHAPTER 3', 'PART 1', 'GTA 6 full gameplay'), tag='Chapter 3 / Part 1', next='Part 2 next'),
 2: dict(hook=[(3, 5677.3, 5680.0, 'car flies across the bridge'), (4, 983.4, 985.6, 'shootout + explosion'), (4, 687.0, 689.6, 'fire -> WASTED')],
         ch=[(3, 2344.0, 'JASON & LUCIA', 'Next target'), (3, 2580.0, 'LUCIA', 'Night break-in'), (3, 3337.0, 'LUCIA', 'Hit Donovan Banks & Co.'), (3, 4800.0, 'JASON & LUCIA', 'Night shootout'),
             (3, 4995.0, 'JASON & LUCIA', 'Night in'), (3, 5850.0, 'JASON & LUCIA', 'Meet Brian & Lori'), (3, 6460.0, 'LUCIA', 'The port job'),
             (4, 6.0, 'JASON', 'Hunting the drug lab'), (4, 960.0, 'JASON', 'Raiding the lab'), (4, 2420.0, 'JASON & LUCIA', 'Shopping spree'),
             (4, 2892.0, 'LUCIA', 'Steal the car for Raul'), (4, 4110.0, 'LUCIA', 'Meeting with Raul')],
         sub=(4, 4205.0), done=(4, 4232.0, 'CHAPTER 3', 'PART 2', 'More Chapter 3 next'), end_still=(4, 4190.0),
         hook_card=('CHAPTER 3', 'PART 2', 'GTA 6 full gameplay'), tag='Chapter 3 / Part 2', next='Chapter 3 continues'),
}
SHAPES = ['triangle', 'circle', 'cross', 'square']
# nudity rule (2026-12-01): static boxes per club shot, proxy 960x540 units, marked on 1 s gridded sheets (sheets/cg_*.jpg)
CLUB_BOX = [(2726.5, 2728.5, 560, 20, 900, 300), (2728.5, 2729.6, 640, 20, 960, 280), (2729.67, 2730.6, 40, 20, 360, 400), (2731.6, 2733.5, 420, 60, 960, 480), (2730.6, 2731.6, 0, 60, 220, 300),
            (2733.5, 2735.0, 360, 60, 960, 540), (2734.5, 2736.8, 540, 80, 900, 540), (2736.8, 2737.8, 700, 40, 960, 300), (2743.5, 2745.97, 100, 120, 460, 480),
            (2745.97, 2748.9, 240, 140, 480, 460), (2747.9, 2749.0, 100, 120, 320, 460), (2749.0, 2749.65, 420, 0, 760, 540), (2748.8, 2749.8, 0, 180, 200, 420), (2748.8, 2749.8, 560, 220, 960, 540), (2749.6, 2753.73, 0, 0, 560, 540),
            (2753.73, 2754.6, 340, 0, 860, 540), (2754.6, 2755.6, 500, 0, 960, 540), (2755.6, 2758.7, 700, 220, 960, 540), (2760.73, 2764.33, 380, 60, 820, 420),
            (2764.33, 2767.77, 0, 160, 460, 540), (2767.77, 2770.13, 660, 140, 960, 540), (2770.13, 2771.53, 680, 120, 960, 540), (2771.53, 2778.6, 820, 140, 960, 540),
            (2778.6, 2780.87, 0, 0, 620, 540), (2789.67, 2797.23, 640, 0, 960, 460), (2799.03, 2800.6, 480, 40, 820, 520), (2800.6, 2801.6, 300, 40, 640, 480),
            (2801.6, 2803.63, 60, 100, 560, 540), (2802.5, 2803.7, 540, 60, 900, 540)]
PAD, S = 24, 2560 / 960
def bx(x0, y0, x1, y1):
    x0 = max(0, x0 - PAD); y0 = max(0, y0 - PAD); x1 = min(960, x1 + PAD); y1 = min(540, y1 + PAD)
    return [round(x0 * S), round(y0 * S), round((x1 - x0) * S), round((y1 - y0) * S)]

jobs = [['transition', f'trans_{s}', {'shape': s}] for s in SHAPES] + [['subscribe', 'subscribe', {}]]
for P, cfg in PARTS.items():
    BODY = [r for r in BODY_ALL if ((r[0], r[1]) < SPLIT) == (P == 1)]
    if P == 1: BODY[-1] = (BODY[-1][0], BODY[-1][1], min(BODY[-1][2], SPLIT[1]))
    else:
        first = [r for r in BODY_ALL if r[0] == SPLIT[0] and r[1] < SPLIT[1] < r[2]]
        if first: BODY.insert(0, (SPLIT[0], SPLIT[1], first[0][2]))
    pieces, t = [], 0.0
    def add(p):
        global t
        p.setdefault('dur', round(p['b'] - p['a'], 6)); p['out'] = q(t); pieces.append(p); t = q(t + p['dur'])
    for k, a, b, note in cfg['hook']: add({'kind': 'src', 'k': k, 'a': q(a), 'b': q(b), 'cold': True, 'note': 'hook: ' + note})
    hook_len = t
    add({'kind': 'still', 'k': BODY[0][0], 'at': BODY[0][1] + 1.0, 'dur': STING, 'a': 0, 'b': STING, 'note': 'brand sting'})
    seg_out, n, xfs = [], len(BODY), []
    for j, (k, a, b) in enumerate(BODY):
        a, b = q(a), q(b)
        xin = xfs[-1] if j else 0
        xout = (LIGHT_JOIN.get((k, BODY[j + 1][0]), 2) if BODY[j + 1][0] != k else (10 if any(tk == k and ta >= b - 1 and tb <= BODY[j + 1][1] + 1 for tk, ta, tb in TRIMS) else 2)) * F if j < n - 1 else 0   # trim joins jump in time: 10-frame dissolve (RULES 2026-10-16)
        xout = q(xout); xfs.append(xout)
        lo, hi = q(a + xin), q(b - xout)
        seg_out.append(q(t - xin))
        x = lo
        while hi - x >= F:
            ends = [hi, q(x + 30)] + [c for c in CLUB[1:] if k == CLUB[0] and c > x + F]
            y = min(ends)
            p = {'kind': 'src', 'k': k, 'a': x, 'b': y}
            if k == CLUB[0] and CLUB[1] <= x < CLUB[2]: p['club'] = CLUB[1]
            add(p); x = y
        if j < n - 1:
            k2, a2, _ = BODY[j + 1]
            add({'kind': 'xf', 'k': k, 'a': hi, 'b': b, 'k2': k2, 'a2': q(a2), 'b2': q(a2 + xout)})
    end_at = t
    add({'kind': 'still', 'k': cfg['end_still'][0], 'at': cfg['end_still'][1], 'dur': END, 'a': 0, 'b': END, 'blur': True, 'note': 'end screen'})

    def src2out(k, x):
        for j, (kk, a, b) in enumerate(BODY):
            if kk == k and q(a) <= x < q(b) + 1e-6: return q(seg_out[j] + x - q(a))
        # snap forward to the next kept range of that file
        nxt = [(a, j) for j, (kk, a, b) in enumerate(BODY) if kk == k and a > x]
        if nxt and nxt[0][0] - x < 120: return q(seg_out[nxt[0][1]] + 0.0)   # anchor inside a trim: the next kept moment
        raise ValueError((k, x))
    pre = f'p{P}_'
    ov = [{'file': pre + 'card_hook', 'at': 0.3, 'len': 3.4}, {'file': pre + 'intro', 'at': hook_len, 'len': STING, 'sfx': 'intro_long', 'full': True}]
    chapters = [(0.0, 'Cold open')]
    for i, (k, s, who, name) in enumerate(cfg['ch']):
        o = src2out(k, s) if i else q(hook_len + STING)
        if i: ov.append({'file': f'trans_{SHAPES[(i - 1) % 4]}', 'at': q(o - 0.46), 'len': 1.0, 'sfx': 'transition'})
        ov.append({'file': f'{pre}card_{i}', 'at': q(o + 0.25), 'len': 3.4})
        chapters.append((o, name))
        jobs.append(['myth_card', f'{pre}card_{i}', {'label': who, 'num': f'{i + 1:02d}', 'name': name, 'shape': SHAPES[i % 4]}])
    ov.append({'file': 'subscribe', 'at': src2out(*cfg['sub']), 'len': 3.4, 'sfx': 'subscribe'})
    ov.append({'file': pre + 'card_done', 'at': src2out(*cfg['done'][:2]), 'len': 3.4})
    ov.append({'file': pre + 'outro', 'at': end_at, 'len': END, 'sfx': 'outro_long', 'full': True})
    lab, num, name = cfg['hook_card']
    jobs += [['myth_card', pre + 'card_hook', {'label': lab, 'num': num, 'name': name, 'shape': 'circle'}],
             ['myth_card', pre + 'card_done', {'label': cfg['done'][2], 'num': cfg['done'][3], 'name': cfg['done'][4], 'shape': 'square'}],
             ['intro_long', pre + 'intro', {'note': 'GTA 6', 'tag': cfg['tag'], 'kind': 'gameplay'}],
             ['outro_long', pre + 'outro', {'next': cfg['next'], 'right': 'Best video', 'goal': ''}]]
    blur = []
    if P == 1:
        for a, b, *box in CLUB_BOX:
            blur.append({'a': src2out(2, q(a)), 'b': src2out(2, q(b - F)) + F, 'box': bx(*box), 'src': [a, b]})
        json.dump({'club': CLUB, 'boxes': [{'a': a, 'b': b, 'box': bx(*box)} for a, b, *box in CLUB_BOX]}, open('blur_src.json', 'w'), indent=0)
    for i, p in enumerate(pieces): p['id'] = f"{i:04d}_{p['kind']}"
    json.dump(pieces, open(pre + 'pieces.json', 'w'), indent=0)
    json.dump({'overlays': ov, 'dur': t, 'chapters': chapters, 'seg_out': seg_out, 'body': BODY, 'hook_len': hook_len, 'end_at': end_at}, open(pre + 'overlays.json', 'w'), indent=0)
    json.dump(blur, open(pre + 'blur_out.json', 'w'), indent=0)
    # self-checks: pieces tile the clock, overlays inside the video, chapters ordered and >= 10 s apart (YouTube rule)
    assert all(abs(pieces[i]['out'] + pieces[i]['dur'] - pieces[i + 1]['out']) < 1e-4 for i in range(len(pieces) - 1))
    assert all(p['dur'] > 0 for p in pieces), [p for p in pieces if p['dur'] <= 0]
    assert all(0 <= o['at'] and o['at'] + o['len'] <= t + 1e-4 for o in ov), [o for o in ov if o['at'] + o['len'] > t]
    assert all(chapters[i + 1][0] - chapters[i][0] >= 10 for i in range(len(chapters) - 1)), chapters
    f = lambda x: f"{int(x // 3600)}:{int(x % 3600 // 60):02d}:{x % 60:05.2f}"
    print(f'PART {P}:', len(pieces), 'pieces', f(t), len(ov), 'overlays', len(blur), 'blur boxes')
    for c in chapters: print('  ', f(c[0]), c[1])
json.dump(jobs, open('gfx/jobs.json', 'w'), indent=0)
