"""python audio.py P -> p{P}_audio.wav: episode audio on the final clock, sample-exact (1600 samples per frame). Gameplay only: ORIGINAL game sound.
Hook clips: 20 ms fades. Joins: constant-power crossfade over the video crossfade. Sting / end screen: brand sounds only.
Part 1 club (in-game music off, room silent): Kevin MacLeod CC BY bed, muffled in the back office and lobby, ducked 6 dB under dialogue.
Then loud.py P -> -14 LUFS, TP <= -1.5 dBTP on the AAC. Adapted from the approved Ch.2 audio.py (multi-file sources)."""
import json, subprocess, sys, numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt
P = int(sys.argv[1]); SR, FPS = 48000, 30; SPF = SR // FPS
SFX = r"%USERPROFILE%\.claude\skills\video-edit\brand\sfx"
PC = json.load(open(f'p{P}_pieces.json')); O = json.load(open(f'p{P}_overlays.json')); OV = O['overlays']; BODY, SEG = O['body'], O['seg_out']
def q(t): return round(round(t * FPS) / FPS, 6)
def src2out(k, x):
    for j, (kk, a, b) in enumerate(BODY):
        if kk == k and q(a) <= x < q(b) + 1e-6: return SEG[j] + x - q(a)
    raise ValueError((k, x))
G = {k: sf.SoundFile(f'game_{k}.wav') for k in range(5)}
def rd(k, a, n):
    g = G[k]; g.seek(int(round(a * SR))); x = g.read(n, dtype='float32')
    x = x if x.ndim == 2 else np.repeat(x[:, None], 2, 1)
    return np.pad(x, ((0, n - len(x)), (0, 0))) if len(x) < n else x
def wav(path):
    r = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-ar', str(SR), '-ac', '2', '-f', 'f32le', '-'], capture_output=True, check=True)
    return np.frombuffer(r.stdout, np.float32).reshape(-1, 2).copy()
def lufs(x):
    sf.write('logs/_m.wav', x, SR); o = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', 'logs/_m.wav', '-af', 'ebur128', '-f', 'null', '-'], capture_output=True, text=True).stderr
    return float([l for l in o.splitlines() if l.strip().startswith('I:')][-1].split()[1])

total = round(sum(round(p['dur'] * FPS) for p in PC) * SPF)
buf = np.zeros((total, 2), np.float32)
for p in PC:
    i0 = round(p['out'] * FPS) * SPF; n = round(p['dur'] * FPS) * SPF; k = p['kind']
    if k == 'src':
        x = rd(p['k'], p['a'], n)
        if p.get('cold'): f = int(0.02 * SR); r = np.linspace(0, 1, f, dtype=np.float32)[:, None]; x[:f] *= r; x[-f:] *= r[::-1]
    elif k == 'xf':
        w = np.linspace(0, np.pi / 2, n, dtype=np.float32)[:, None]; x = rd(p['k'], p['a'], n) * np.cos(w) + rd(p['k2'], p['a2'], n) * np.sin(w)
    else: x = np.zeros((n, 2), np.float32)
    buf[i0:i0 + n] = x

if P == 1:   # --- club music bed (Jack of Hearts, file 2)
    MUS = [r'music_dl\Club_Diver.mp3', r'music_dl\Ouroboros.mp3']; XFM = 3.0
    T_DOOR, T_IN, T_BACK0, T_BACK1, T_FRONT0, T_FRONT1, T_LOBBY0, T_LOBBY1, T_END = 2633.0, 2640.0, 2668.0, 2670.0, 2695.0, 2697.0, 2805.0, 2808.0, 2822.0
    o0, o1 = src2out(2, T_DOOR), src2out(2, T_END); need = int((o1 - o0) * SR) + SR
    m = wav(MUS[0])
    for fn in MUS[1:]:
        y = wav(fn); L = int(XFM * SR); w = np.linspace(0, np.pi / 2, L, dtype=np.float32)[:, None]
        m = np.concatenate([m[:-L], m[-L:] * np.cos(w) + y[:L] * np.sin(w), y[L:]])
    assert len(m) >= need, (len(m) / SR, need / SR)
    m = m[:need]; m *= 10 ** ((-29.0 - lufs(m)) / 20)
    muf = sosfilt(butter(4, 900, 'low', fs=SR, output='sos'), m, axis=0).astype(np.float32) * 10 ** (-3 / 20)
    t = o0 + np.arange(need) / SR
    def ramp(t, a, b): return np.clip((t - a) / (b - a), 0, 1)
    so = lambda x: src2out(2, x)
    full = (ramp(t, so(T_DOOR), so(T_IN)) * (1 - ramp(t, so(T_BACK0), so(T_BACK1))) + ramp(t, so(T_FRONT0), so(T_FRONT1))) * (1 - ramp(t, so(T_LOBBY0), so(T_LOBBY1)))
    full = np.clip(full, 0, 1)
    lvl = ramp(t, o0, o0 + 2.0) * (1 - ramp(t, so(T_LOBBY1), so(T_END)))
    bed = (m * full[:, None] + muf * (1 - full[:, None])) * lvl[:, None]
    i0 = int(round(o0 * SR)); g = buf[i0:i0 + need].mean(1)
    sp = sosfilt(butter(4, [300, 3400], 'band', fs=SR, output='sos'), g)
    B = SR // 20; nb = len(sp) // B; lv = 10 * np.log10((sp[:nb * B].reshape(nb, B) ** 2).mean(1) + 1e-12)
    d = np.clip((lv - (np.percentile(lv, 40) + 3)) / 6, 0, 1)
    sm = np.zeros_like(d); a_up, a_dn = 1 - np.exp(-0.05 / 0.15), 1 - np.exp(-0.05 / 0.4)
    for i in range(1, nb): sm[i] = sm[i - 1] + (a_up if d[i] > sm[i - 1] else a_dn) * (d[i] - sm[i - 1])
    bed *= (10 ** (-6 * np.interp(np.arange(need) / B, np.arange(nb), sm) / 20))[:, None].astype(np.float32)
    buf[i0:i0 + need] += bed
    sf.write('logs/club_bed.wav', bed, SR, subtype='FLOAT')
    print(f'club music {o0:.2f}-{o1:.2f} s out', flush=True)

cache = {}
for o in OV:
    if 'sfx' not in o: continue
    s = cache.setdefault(o['sfx'], wav(f"{SFX}\\{o['sfx']}.wav"))
    i = int(round(o['at'] * SR)); j = min(total, i + len(s)); buf[i:j] += s[:j - i] * (0.7 if o['sfx'] == 'transition' else 1.0)
sf.write(f'p{P}_audio.wav', buf, SR, subtype='FLOAT', format='RF64')
print('samples', total, 'AUDIO_DONE', flush=True)
