"""plan_myths.json -> timeline.json: body segments on the output clock (frame grid), myth start markers and verdict-stamp times."""
import json, re
FPS = 30
def q(t): return round(round(t * FPS) / FPS, 6)
P = json.load(open('plan_myths.json'))
seg = json.load(open('transcript/segments.json', encoding='utf-8'))
FORCE = {11: 2367.0, 12: 2417.4, 21: 6417.6, 23: 7281.3, 31: 10843.6, 32: 11000.1, 34: 12988.2, 36: 13913.4}  # verdict lines the regex misses (src seconds)
V = re.compile(r'कंफ|कन्फ|confirm|Confirm|बस्ट|busted|Busted|वस्टेड|आधी सही')
body, marks, out = [], [], 0.0
for p in P:
    m = {'num': p['num'], 'name': p['name'], 'verdict': p['verdict'], 'out': q(out)}
    vt = None; forced = False
    for a, b in p['keep']:
        a, b = q(a), q(b)
        if b - a < 0.3: continue   # a fragment this short only flickers
        # verdict stamp lands on the first verdict word of the LAST verdict sentence kept in this myth
        for s in seg:
            if not forced and a <= s['start'] < b and V.search(s['text']): vt = q(out + (s['start'] - a))
        if p['num'] in FORCE and a <= FORCE[p['num']] < b: vt = q(out + FORCE[p['num']] - a); forced = True
        body.append({'a': a, 'b': b, 'out': q(out), 'myth': p['num']}); out = q(out + b - a)
    m['verdict_out'] = vt if p['verdict'] else None
    marks.append(m)
json.dump({'body': body, 'marks': marks, 'dur': out}, open('timeline.json', 'w'), indent=0)
miss = [m['num'] for m in marks if m['verdict'] and m['verdict_out'] is None]
print(f'{len(body)} segments, {out/60:.2f} min; verdict stamp missing for: {miss}')
for m in marks: print(m['num'], m['out'], m['verdict'], m['verdict_out'])
