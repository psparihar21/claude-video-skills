import numpy as np, json
Z = np.load('scores.npz'); E = {k: np.load(f'env_{k}.npy') for k in range(5)}
def spans(flag, gap):
    w = []; i = 0; n = len(flag)
    while i < n:
        if flag[i]:
            j = i
            while j < n and flag[j]: j += 1
            if w and i - w[-1][1] <= gap: w[-1][1] = j
            else: w.append([i, j])
            i = j
        else: i += 1
    return w
out = []
for k in range(5):
    n = len(Z[f'map_icons_{k}']); au = np.full(n, -30.0); m = min(n, len(E[k])); au[:m] = E[k][:m]
    sd, hf = Z[f'std_{k}'], Z[f'hf_{k}']
    F = {'map': Z[f'map_icons_{k}'] > 0.5, 'pause': (Z[f'pmenu_{k}'] > 0.6) | ((au < -50) & (hf < 2.0) & (sd > 9)),
         'wheel': Z[f'wheel_{k}'] > 0.6, 'flat': (sd < 9) & (hf < 1.0)}
    for c, f in F.items():
        for a, b in spans(f, 4):
            d = (b - a) / 2
            if (c == 'wheel' and d < 3) or (c == 'flat' and d < 2) or (c == 'pause' and d < 1): continue
            out.append([k, a / 2, b / 2, c])
out.sort()
M = []
for s in out:
    if M and M[-1][0] == s[0] and s[1] - M[-1][2] <= 2.5: M[-1][2] = max(M[-1][2], s[2]); M[-1][3] += ('+' + s[3]) if s[3] not in M[-1][3] else ''
    else: M.append(list(s))
json.dump(M, open('menu_cand2.json', 'w'))
f = lambda t: f"{int(t // 3600)}:{int(t % 3600 // 60):02d}:{t % 60:04.1f}"
tot = 0
for i, (k, a, b, c) in enumerate(M): tot += b - a; print(i, k, f(a), f(b), f"{b - a:5.1f}", c)
print(len(M), 'spans', round(tot / 60, 1), 'min')
