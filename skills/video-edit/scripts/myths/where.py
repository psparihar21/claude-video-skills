"""preview time -> source time / myth; per-myth review sheets transcript/myth/NN.txt (kept ranges on the output clock + every
transcript line in the myth's source ranges, K = kept, - = cut)."""
import json, sys
P = json.load(open('pieces.json')); plan = json.load(open('plan_myths.json'))
seg = json.load(open('transcript/segments.json', encoding='utf-8'))
def mmss(t): return f'{int(t // 60):02d}:{t % 60:05.2f}'
def o2s(t):
    for p in P:
        if p['out'] <= t < p['out'] + p['dur']:
            if p['kind'] in ('src', 'hold'): return p['a'] + t - p['out'], p.get('myth'), p['kind']
            return p.get('a', 0), p.get('myth'), p['kind']
def s2o(x):
    for p in P:
        if p['kind'] in ('src', 'hold') and not p.get('cold') and p['a'] <= x < p['b']: return p['out'] + x - p['a']
_s = open('scripts/myth_plan.py', encoding='utf-8-sig').read(); exec(_s[_s.index('MYTHS = ['):_s.index('JUNK =')])
for num, name, ver, rngs in MYTHS:
    pl = next(p for p in plan if p['num'] == num); K = pl['keep']
    L = [f"MYTH {num} {name} verdict {ver}  ranges {rngs}"]
    for a, b in K:
        o = s2o(a); L.append(f"  keep {a:9.2f}-{b:9.2f} ({b-a:5.1f}s)  out {mmss(o) if o is not None else '--'}")
    lo, hi = min(a for a, b in rngs) - 20, max(b for a, b in rngs) + 20
    for s in seg:
        if lo <= s['start'] < hi:
            k = 'K' if any(a <= s['start'] + 0.3 < b for a, b in K) else '-'
            o = s2o(s['start'] + 0.3)
            L.append(f"{s['start']:9.2f}-{s['end']:8.2f} {k} {mmss(o) if o else '     --'} {s['text']}")
    open(f'transcript/myth/{num:03d}.txt', 'w', encoding='utf-8').write('\n'.join(L))
for a in sys.argv[1:]:
    m, s = a.split(':'); t = int(m) * 60 + float(s); r = o2s(t)
    print(a, '->', f'src {r[0]:.2f}' if r else None, 'myth', r[1] if r else '', r[2] if r else '')
