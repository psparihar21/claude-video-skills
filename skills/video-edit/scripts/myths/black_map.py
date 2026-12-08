"""black spans found in the preview (output clock) -> source spans to drop (black_src.json). Keeps 0.15 s of black at each side so the fade into/out of black still reads."""
import json, re
P = json.load(open('pieces.json')); out = []
for line in open('black_out.txt'):
    a, b = map(float, re.findall(r'[\d.]+', line))
    for p in P:
        if p['kind'] != 'src' or p.get('cold'): continue
        s, e = max(a, p['out']), min(b, p['out'] + p['dur'])
        if e - s > 0.5: out.append([round(p['a'] + s - p['out'] + 0.15, 3), round(p['a'] + e - p['out'] - 0.15, 3)])
json.dump(out, open('black_src.json', 'w')); print(len(out), 'spans', round(sum(b - a for a, b in out), 1), 's')
