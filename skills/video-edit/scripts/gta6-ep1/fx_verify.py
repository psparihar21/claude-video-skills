"""Every frame of each re-rendered window against the same frames of the old piece: identical outside the effects, different inside."""
import json, subprocess, numpy as np
X = json.load(open('fx.json')); bad = 0
def g(args, n):
    b = subprocess.run(['ffmpeg', '-v', 'error'] + args + ['-vf', 'scale=320:180:flags=area,format=gray', '-frames:v', str(n), '-f', 'rawvideo', '-'], capture_output=True).stdout
    return np.frombuffer(b, np.uint8).reshape(-1, 180, 320).astype(float)
for x in X:
    for w in x['windows']:
        n = w['k1'] - w['k0']; new = g(['-i', f"fx/seg/{x['id']}_{w['k0']}.mp4"], n); old = g(['-ss', f"{w['k0']/30:.6f}", '-i', f"pieces/{x['id']}.mp4"], n)
        assert len(new) == len(old) == n, (x['id'], len(new), len(old), n)
        d = np.abs(new - old).mean((1, 2)); ins = np.zeros(n, bool)
        for e in w['fx']: ins[e['f0'] - w['k0']:e['f1'] - w['k0']] = True
        o = d[~ins].max() if (~ins).any() else 0.0
        ok = o < 1.5 and all(d[e['f0'] - w['k0']:e['f1'] - w['k0']].mean() > 0.5 for e in w['fx']); bad += not ok
        print('ok ' if ok else 'BAD', x['id'], w['k0'], n, 'outside max %.2f' % o, 'inside mean %.1f' % d[ins].mean())
print('FX_VERIFY', 'PASS' if not bad else f'{bad} BAD')
