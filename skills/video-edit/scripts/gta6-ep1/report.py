"""Writes EDIT_REPORT.md tables (runtime, cuts, music removals, chapters) from plan.json, pieces.json, music_log.json, checks.json.
The copy blocks (titles, description, tags) and flags live in report_copy.md and are appended verbatim."""
import json, os
OUT = r"%USERPROFILE%\Videos\pipeline\GTA6-Ep1"
P = json.load(open('pieces.json')); plan = json.load(open('plan.json')); ML = json.load(open('music_plan.json'))
FPS = 30
def hms(t, ms=False):
    t = max(0, t); h = int(t // 3600); m = int(t % 3600 // 60); s = t % 60
    return (f"{h}:{m:02d}:{s:04.1f}" if ms else (f"{h}:{m:02d}:{int(s):02d}" if h else f"{m}:{int(s):02d}"))
# source -> final time
def final_of(src):
    o = 0.0
    for p in P:
        d = round(p['dur'] * FPS) / FPS
        if p['kind'] in ('src', 'menu', 'intro', 'thanks') and not p.get('cold') and p['a'] <= src < p['b']: return o + src - p['a']
        o += d
    return None
CH = [(None, 'Cold open + intro'), (6.4, 'The countdown: GTA 6 unlocks at midnight'), (186.6, 'First boot & the opening scene'), (540, '"Nine months ago": prison'),
      (1530, 'Into the water'), (1890, 'The fishing-boat crew'), (2160, 'Boat ride across Leonida'), (2430, 'Swamp compound shootout'), (3000, 'Seaplane escape'),
      (3360, "Landing at Brian's marina"), (3600, 'Night drive'), (4080, 'Morning at the house'), (4500, 'Free roam: highway chaos'), (5640, 'Peacock Bay'),
      (6000, 'Sunset cruise in the convertible'), (6300, 'Gun shop'), (6600, 'Night errands & pawn shop'), (7200, 'Rooftops & the cops')]
total = sum(round(p['dur'] * FPS) for p in P) / FPS
chapters = []
for src, name in CH:
    t = 0.0 if src is None else final_of(src)
    if t is None:  # source time fell in a cut: use next kept frame
        t = min(x for x in (final_of(a + 0.1) for a, b in plan['keep'] if a >= src) if x is not None)  # +0.1 s skips the 2-frame crossfade
    chapters.append((t, name, src))
chapters.append((total - 15.0, 'End screen', None))
json.dump([[t, n, s] for t, n, s in chapters], open('chapters.json', 'w'))
cats = {}
for a, b, k in plan['cuts']: cats[k] = cats.get(k, 0) + b - a
L = ['# GTA 6 – Episode 1 — Edit report', '', f'**Final runtime: {hms(total)}** ({total:.1f} s; source 2:10:19). Removed from the source: {sum(cats.values())/60:.1f} min.', '',
     '## Time removed by category', '| Category | Removed | Cuts |', '|---|---|---|']
for k, v in sorted(cats.items(), key=lambda x: -x[1]):
    L.append(f"| {k} | {v/60:.1f} min ({v:.0f} s) | {sum(1 for c in plan['cuts'] if c[2] == k)} |")
L += ['', 'Added: 20 s cold open, 6.4 s intro graphics (over the first 6.4 s of footage), 3.5 s thanks card (over the last 3.5 s), 15 s end screen.', '',
      '## Every cut (source timestamps)', '| # | Source in | Duration | Category |', '|---|---|---|---|']
for i, (a, b, k) in enumerate(plan['cuts'], 1): L.append(f"| {i} | {hms(a, True)} | {b-a:.1f} s | {k} |")
L += ['', 'Paused while you were talking (kept, the pause menu replaced by its own blurred backdrop; at 9:56 and 10:28 the camera is shown large on top): ' +
      ', '.join(f"{hms(p['a'])}–{hms(p['b'])}" for p in P if p['kind'] == 'menu') + '.', '',
      '## Game music', 'Kept at your request (25 Nov): the original game track is used everywhere, with no music separation and no mutes. Content ID claims are possible.', '']
L += ['', '## YouTube chapters (copy-paste)', '```'] + [f"{hms(t)} {n}" for t, n, _ in chapters[:-1]] + ['```', '']
fx = [(x['start'] + e['f0'], e) for x in json.load(open('fx.json')) for w in x['windows'] for e in w['fx']]
L += ['## Punch-in zooms and lower-thirds (picture only; cuts and sound unchanged)', '| Final time | What |', '|---|---|'] + [
    f"| {hms(f / FPS)} | " + (f"lower-third, 3.6 s: {e['text']}" if e['type'] == 'lt' else f"punch-in {round(e['z'] * 100)}%, {(e['f1'] - e['f0']) / FPS:.1f} s: {e['note']}") + ' |' for f, e in fx] + ['']
if os.path.exists('checks.md'): L += [open('checks.md', encoding='utf-8').read(), '']
if os.path.exists('report_copy.md'): L += [open('report_copy.md', encoding='utf-8').read()]
open(os.path.join(OUT, 'EDIT_REPORT.md'), 'w', encoding='utf-8').write('\n'.join(L))
print('report written', hms(total), len(chapters), 'chapters')
for t, n, s in chapters: print(hms(t), n, s)
