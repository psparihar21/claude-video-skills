"""trim_plan.py GAP HEAD TAIL [--write] : tighten the kept body (user, 2026-12-07: "too long ... remove the parts where I'm pausing or
doing unnecessary things, but never anything for the story or conversations between the characters").
Story  = on-screen subtitle / objective text (sub_k.npy, stable centred text in the subtitle band), padded 2.0 s before, 3.0 s after.
Action = sharp loud onsets (gunfire, crashes, explosions) >= 3 per second, padded 3 s; plus PROTECT (races, chases, shootouts by eye).
Every stretch inside the body with neither, longer than GAP s, keeps HEAD s at its start and TAIL s at its end; the middle goes.
--write -> trims.json (cuts added to plan.py). Prints the removed time per file and the 20 longest trims."""
import sys, json, numpy as np, soundfile as sf
GAP, HEAD, TAIL = map(float, sys.argv[1:4]); WRITE = '--write' in sys.argv
body = [tuple(x) for x in json.load(open('body.json'))]
PROTECT = json.load(open('protect.json'))
def dil(m, before, after):
    out = m.copy(); idx = np.flatnonzero(m)
    for i in idx: out[max(0, i - int(before * 2)):i + int(after * 2) + 1] = True
    return out
trims = []; tot_rm = 0
for k in range(5):
    S = np.load(f'sub_{k}.npy'); n = len(S)
    story = dil(S > 25, 2.0, 3.0)
    x, sr = sf.read(f'game_{k}.wav', dtype='float32'); m = np.abs(x).max(1); h = sr // 100; nn = len(m) // h
    p10 = m[:nn * h].reshape(nn, h).max(1); loud = p10 > 0.35; on = np.concatenate([[0], loud[1:] & ~loud[:-1]]).astype(float)
    half = on[:nn // 50 * 50].reshape(-1, 50).sum(1)            # onsets per 0.5 s
    dens = np.convolve(half, np.ones(2), 'same')                 # per second
    act = np.zeros(n, bool); a_ = min(n, len(dens)); act[:a_] = dens[:a_] >= 3
    act = dil(act, 3.0, 3.0)
    keep = story | act
    for kk, a, b in PROTECT:
        if kk == k: keep[int(a * 2):int(b * 2) + 1] = True
    rm = 0
    for kk, a, b in body:
        if kk != k: continue
        i0, i1 = int(np.ceil(a * 2)), int(b * 2); i = i0
        while i < i1:
            if not keep[i]:
                j = i
                while j < i1 and not keep[j]: j += 1
                L = (j - i) / 2
                if L >= GAP:
                    ca, cb = i / 2 + HEAD, j / 2 - TAIL
                    trims.append([k, round(ca, 2), round(cb, 2)]); rm += cb - ca
                i = j
            else: i += 1
    tot_rm += rm; print('file', k, 'trim', round(rm / 60, 1), 'min')
kept = sum(b - a for _, a, b in body)
print(f'GAP {GAP} HEAD {HEAD} TAIL {TAIL}: remove {tot_rm / 60:.1f} min of {kept / 60:.1f} -> {(kept - tot_rm) / 3600:.2f} h, {len(trims)} trims')
f = lambda t: f"{int(t // 3600)}:{int(t % 3600 // 60):02d}:{t % 60:04.1f}"
for k, a, b in sorted(trims, key=lambda t: t[1] - t[2])[:20]: print('  ', k, f(a), f(b), f'{b - a:.0f}s')
if WRITE: json.dump(trims, open('trims.json', 'w'))

