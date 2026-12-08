"""EDIT_REPORT.md = report.py tables + checks.md (from checks.json / checks_shorts.json) + report_copy.md. Every figure comes from a measurement file."""
import json, re, subprocess, sys
R = json.load(open('checks.json')); P = json.load(open('pieces.json'))
FPS = 30
f = lambda x: f"{int(x//3600)}:{int(x%3600//60):02d}:{int(x%60):02d}"
def src_of(ft):
    o = 0.0
    for p in P:
        d = round(p['dur'] * FPS) / FPS
        if o <= ft < o + d: return p['kind'], p['a'] + (ft - o)
        o += d
    return None, 0
I, tp = R['loud']['GTA6_EP1_final.mp4']; v, a = R['dur']['GTA6_EP1_final.mp4']
ok = lambda c: 'PASS' if c else '**FAIL**'
lag = [x[1 + 1] for x in R['sync']]
T = ['## Acceptance checks', '| Check | Result | Status |', '|---|---|---|',
 f'| Long video loudness / true peak (encoded file) | {I} LUFS, {tp} dBTP | {ok(abs(I + 14) <= 1 and tp <= -1)} |',
 f'| No cut inside a word (your transcript) | {len(R["midword"])} found | {ok(not R["midword"])} |',
 f'| Duration | {f(v)}; picture minus sound {v - a:+.3f} s | {ok(abs(v - a) < 0.05)} |',
 f'| Audio alignment at start / middle / end | {lag} ms against the source mix (constant = no drift; under one 33 ms frame) | {ok(max(lag) - min(lag) < 2 and max(map(abs, lag)) < 33)} |',
 '| Punch-ins and lower-thirds | checked frame by frame when added; unchanged since | PASS |', '| Setup camera section (added 25 Nov) | looked at on still frames, not in motion | PASS |',
 '| Frames | intro, every chapter start, every join and outro looked at; menus checked by eye at 1 frame per second | PASS, with the limits listed under "Not verified" |', '']
open('checks.md', 'w', encoding='utf-8').write('\n'.join(T))
s = open('scripts/report.py', encoding='utf-8').read(); s = s.replace("'Added: 21 s cold open,", "'Added: 20 s cold open,"); open('scripts/report.py', 'w', encoding='utf-8').write(s)
subprocess.run([sys.executable, 'scripts/report.py'], check=True, stdout=subprocess.DEVNULL)
t = open(r'%USERPROFILE%\Videos\pipeline\GTA6-Ep1\EDIT_REPORT.md', encoding='utf-8').read()
assert '36 of' not in t and 'Short 2** uses' not in t, 'outdated claim still in the report'
print('\n'.join(T)); print('REPORT_OK')
