import numpy as np, json
Z = np.load('scores.npz'); E = {k: np.load(f'env_{k}.npy') for k in range(5)}
def spans(flag, gap=3, minlen=1):
    w = []; i = 0; n = len(flag)
    while i < n:
        if flag[i]:
            j = i
            while j < n and flag[j]: j += 1
            if w and i - w[-1][1] <= gap: w[-1][1] = j
            else: w.append([i, j])
            i = j
        else: i += 1
    return [s for s in w if s[1] - s[0] >= minlen]
out = []
for k in range(5):
    mi, ph, pl, sd, hf = Z[f'map_icons_{k}'], Z[f'pause_hints_{k}'], Z[f'pause_list_{k}'], Z[f'std_{k}'], Z[f'hf_{k}']
    n = len(mi); au = np.full(n, -30.0); m = min(n, len(E[k])); au[:m] = E[k][:m]
    flag = {'map': mi > 0.5, 'pause': (pl > 0.45) | ((ph > 0.5) & (hf < 3.0)), 'flat': (sd < 9) & (hf < 1.0)}
    for c, f in flag.items():
        for a, b in spans(f, gap=3, minlen=2 if c != 'flat' else 4):
            out.append({'k': k, 'a': a / 2, 'b': b / 2, 'c': c, 'aud': round(float(np.median(au[a:b])), 1)})
out.sort(key=lambda s: (s['k'], s['a']))
# merge overlapping/adjacent across classes
M = []
for s in out:
    if M and M[-1]['k'] == s['k'] and s['a'] - M[-1]['b'] <= 2.0: M[-1]['b'] = max(M[-1]['b'], s['b']); M[-1]['c'] += '+' + s['c'] if s['c'] not in M[-1]['c'] else ''
    else: M.append(dict(s))
json.dump(M, open('menu_cand.json', 'w'), indent=0)
f = lambda t: f"{int(t // 3600)}:{int(t % 3600 // 60):02d}:{t % 60:04.1f}"
tot = 0
for i, s in enumerate(M): tot += s['b'] - s['a']; print(i, s['k'], f(s['a']), f(s['b']), f"{s['b'] - s['a']:6.1f}s", s['c'], s['aud'])
print(len(M), 'spans', round(tot / 60, 1), 'min')
