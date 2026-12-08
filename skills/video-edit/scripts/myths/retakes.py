"""Find spoken retakes inside the kept ranges: a phrase (>= 2 words) started again within WIN s.
The last take is the one he finished, so the candidate cut is [start of the first take, start of the last take).
Writes transcript/retakes_cand.txt for review; approved cuts go into RETAKES in myth_plan.py."""
import json, re
WIN, N = 14.0, 2
w = json.load(open('transcript/words.json', encoding='utf-8'))
plan = json.load(open('plan_myths.json'))
def norm(s): return re.sub(r'[^\w]', '', s).replace('ं', '').replace('ँ', '')
for x in w: x['n'] = norm(x['text'])
w = [x for x in w if x['n']]
kept = [(p['num'], a, b) for p in plan for a, b in p['keep']]
def myth_at(t): return next((n for n, a, b in kept if a - 0.5 <= t <= b + 0.5), None)
out, i = [], 0
while i < len(w) - N:
    m = myth_at(w[i]['start'])
    if m is None: i += 1; continue
    gram = [x['n'] for x in w[i:i + N]]
    last = None
    for j in range(i + 1, len(w) - N):
        if w[j]['start'] - w[i]['start'] > WIN: break
        if [x['n'] for x in w[j:j + N]] == gram and j >= i + N: last = j
    if last is None: i += 1; continue
    # chain: the restarted take may itself be restarted again
    while True:
        nxt = None
        for j in range(last + 1, len(w) - N):
            if w[j]['start'] - w[last]['start'] > WIN: break
            if [x['n'] for x in w[j:j + N]] == gram: nxt = j
        if nxt is None: break
        last = nxt
    pause = w[i]['start'] - w[i - 1]['end'] if i else 9
    ctx = ' '.join(x['text'] for x in w if w[i]['start'] - 1.5 <= x['start'] < w[last]['start'] + 4)
    out.append(f"#{m} {w[i]['start']:.2f} -> {w[last]['start']:.2f} ({w[last]['start'] - w[i]['start']:.1f}s, pause before {pause:.2f}) [{' '.join(gram)}]\n    {ctx}")
    i = last
open('transcript/retakes_cand.txt', 'w', encoding='utf-8').write('\n'.join(out))
print(len(out), 'candidates')
