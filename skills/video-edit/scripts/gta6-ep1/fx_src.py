"""Sheet by SOURCE times (mapped into the final): fx_src.py out.jpg a:b:step ..."""
import json, subprocess, sys
P = json.load(open('pieces.json'))
def fin(s):
    o = 0
    for p in P:
        if p['kind'] in ('src', 'menu', 'thanks') and not p.get('cold') and p['a'] <= s < p['b']: return round(o + s - p['a'], 2)
        o += round(p['dur'] * 30) / 30
ts = []
for r in sys.argv[2:]:
    a, b, st = map(float, r.split(':')); n = int((b - a) / st + 1e-6) + 1
    for k in range(n):
        s = round(a + k * st, 2); t = fin(s); print(s, '->', t)
        if t is not None: ts.append(str(t))
subprocess.run([sys.executable, 'scripts/fx_sheet.py', sys.argv[1]] + ts, check=True)
