"""Punch-ins and chapter lower-thirds -> fx.json: per piece, the frame windows to re-render (aligned to the piece's real keyframes).
All audio and cut points stay exactly as they are; only picture inside these windows changes."""
import json, subprocess
FPS = 30
def keyframes(pid):
    o = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v', '-show_entries', 'packet=pts_time,flags', '-of', 'csv=p=0', f'pieces/{pid}.mp4'], capture_output=True, text=True).stdout.split()
    r = [l.split(',') for l in o]; t0 = min(float(x[0]) for x in r)
    return [round((float(x[0]) - t0) * FPS) for x in r if x[1].startswith('K')]
P = json.load(open('pieces.json'))
# src in, src out, zoom, anchor x, anchor y (0 = keep left/top edge, 1 = keep right/bottom), hard = cut in on the frame, note
Z = [(47.0, 49.6, 1.15, 0.0, 1.0, False, 'GTA 6 unlocks'), (640.5, 642.1, 1.13, 0.0, 1.0, False, '"game start ho gaya hai"'),
     (647.9, 650.3, 1.18, 0.0, 1.0, False, '"iske baal ... gajab"'), (651.2, 653.1, 1.15, 0.0, 1.0, False, '"GTA 6 in the house"'),
     (1736.6, 1738.5, 1.15, 0.45, 0.5, False, '"main bach hi nahi sakta tha"'), (3140 + 1/3, 3142.3, 1.15, 0.5, 0.42, True, 'FAILED (plane)'),
     (4765.0, 4767.3, 1.15, 0.45, 0.6, True, 'car flips on the bridge'), (5538.4, 5540.4, 1.15, 0.5, 0.42, True, 'WASTED (hit by car)'),
     (5807.6, 5809.8, 1.14, 0.5, 0.5, False, 'penthouse jump'), (5813 + 29/30, 5815.9, 1.15, 0.5, 0.42, True, 'WASTED (fall)'),
     (7675 + 28/30, 7677.9, 1.15, 0.5, 0.42, True, 'WASTED (cops)')]
LT = {186.6: 'First boot', 540: '"Nine months ago"', 1530: 'Into the water', 1890: 'The fishing-boat crew', 2160: 'Boat ride across Leonida',
      2430: 'Swamp compound shootout', 3000: 'Seaplane escape', 3360: "Landing at Brian's marina", 3600: 'Night drive', 4080: 'Morning at the house',
      4500: 'Free roam: highway chaos', 5640: 'Peacock Bay', 6000: 'Sunset cruise', 6300: 'Gun shop', 6600: 'Night errands & pawn shop', 7200: 'Rooftops & the cops'}
LT_AT = {2160: 2194.8, 4080: 4090.3}                           # title moved off the opening shot (it covered people / was still night)
LT_F = 108                                                     # 3.6 s
starts, o = [], 0
for p in P: starts.append(o); o += round(p['dur'] * FPS)
W = {}                                                         # piece id -> list of effects {f0,f1,...} in piece frames
def add(i, e): W.setdefault(P[i]['id'], []).append(e)
for a, b, z, ax, ay, hard, note in Z:
    hit = 0
    for i, p in enumerate(P):
        if p['kind'] != 'src': continue
        f0 = round((a - p['a']) * FPS); f1 = round((b - p['a']) * FPS); n = round(p['dur'] * FPS)
        if f1 <= 0 or f0 >= n: continue
        add(i, dict(type='zoom', f0=max(0, f0), f1=min(n, f1), z=z, ax=ax, ay=ay, hard=hard, cut_out=f1 >= n, note=note)); hit += 1
    assert hit, note
for t, name, src in json.load(open('chapters.json', encoding='utf-8')):
    if src not in LT: continue
    f = round((t + (LT_AT[src] - src if src in LT_AT else 0.4)) * FPS)   # 0.4 s after the chapter starts
    i = max(k for k in range(len(P)) if starts[k] <= f)
    if P[i]['kind'] == 'xf': i += 1; f = starts[i] + 6
    f0 = f - starts[i]; n = round(P[i]['dur'] * FPS)
    assert P[i]['kind'] in ('src', 'menu') and f0 + LT_F <= n, (name, P[i])
    add(i, dict(type='lt', f0=f0, f1=f0 + LT_F, text=LT[src], png=f'lt_{int(src)}', note='lower-third: ' + LT[src]))
assert sum(e['type'] == 'lt' for v in W.values() for e in v) == len(LT)
out = []
for i, p in enumerate(P):
    if p['id'] not in W: continue
    n = round(p['dur'] * FPS); E = sorted(W[p['id']], key=lambda e: e['f0']); win = []
    for a, b in zip(E, E[1:]): assert a['f1'] <= b['f0'], ('overlapping effects', a, b)
    K = keyframes(p['id']); assert K[0] == 0
    for e in E:
        k0 = max(k for k in K if k <= e['f0']); k1 = min([k for k in K if k >= e['f1']] + [n])
        if win and k0 <= win[-1]['k1']: win[-1]['k1'] = max(win[-1]['k1'], k1); win[-1]['fx'].append(e)
        else: win.append(dict(k0=k0, k1=k1, fx=[e]))
    out.append(dict(id=p['id'], n=n, start=starts[i], windows=win))
json.dump(out, open('fx.json', 'w'), indent=1)
for x in out:
    for w in x['windows']:
        for e in w['fx']: print(x['id'], f"final {(x['start']+e['f0'])/FPS:8.2f}s", e['note'])
print(sum(w['k1'] - w['k0'] for x in out for w in x['windows']) / FPS, 's to re-render')
