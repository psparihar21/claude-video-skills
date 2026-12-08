"""Episode audio on the final clock, sample-exact (1600 samples per frame), from audio/mix_full.wav (voice + ducked game).
Hook clips: game only, 20 ms fades. Joins: constant-power crossfade over the 2-frame video crossfade. Sting / end screen: brand
sounds only. Brand SFX at each overlay's time (transition, stamp, subscribe). Then limiter + two-pass loudnorm to -14 LUFS,
true peak <= -1.5 dBTP measured on the ENCODED AAC -> episode_audio.m4a."""
import json, re, subprocess, numpy as np, soundfile as sf
SR, FPS = 48000, 30; SPF = SR // FPS
SFX = r"%USERPROFILE%\.claude\skills\video-edit\brand\sfx"
P = json.load(open('pieces.json')); OV = json.load(open('overlays.json'))['overlays']
_raw = open('logs/mix.log', 'rb').read()   # PowerShell *> logs are UTF-16, bash ones UTF-8
GG = float(re.search(r'game .* x([\d.]+)', _raw.decode('utf-16' if b'\x00' in _raw else 'utf-8', errors='ignore')).group(1))
mix, game = sf.SoundFile('audio/mix_full.wav'), sf.SoundFile('audio/game.wav')
def rd(f, a, n):
    f.seek(int(round(a * SR))); x = f.read(n, dtype='float32')
    x = x if x.ndim == 2 else np.repeat(x[:, None], 2, 1)
    return np.pad(x, ((0, n - len(x)), (0, 0))) if len(x) < n else x
def wav(path):
    r = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-ar', str(SR), '-ac', '2', '-f', 'f32le', '-'], capture_output=True, check=True)
    return np.frombuffer(r.stdout, np.float32).reshape(-1, 2).copy()
total = round(sum(round(p['dur'] * FPS) for p in P) * SPF)
buf = np.zeros((total, 2), np.float32)   # ~50 min stereo float = ~1.1 GB: fine on this laptop
for p in P:
    i0 = round(p['out'] * FPS) * SPF; n = round(p['dur'] * FPS) * SPF; k = p['kind']
    if k == 'src' and p.get('cold'):
        x = rd(game, p['a'], n) * GG; f = int(0.02 * SR); r = np.linspace(0, 1, f, dtype=np.float32)[:, None]; x[:f] *= r; x[-f:] *= r[::-1]
    elif k in ('src', 'hold', 'replay'): x = rd(mix, p['a'], n)
    elif k == 'xf':
        w = np.linspace(0, np.pi / 2, n, dtype=np.float32)[:, None]; x = rd(mix, p['a'], n) * np.cos(w) + rd(mix, p['a2'], n) * np.sin(w)
    else: x = np.zeros((n, 2), np.float32)
    buf[i0:i0 + n] = x
# stamp thud (no brand file for it): 70 Hz knock + short noise slap, 0.35 s
t = np.arange(int(0.35 * SR)) / SR; rng = np.random.default_rng(3)
thud = (0.9 * np.sin(2 * np.pi * 70 * t) * np.exp(-t * 14) + 0.35 * rng.standard_normal(len(t)) * np.exp(-t * 60)).astype(np.float32)
cache = {'stamp': np.repeat(thud[:, None], 2, 1) * 0.5}
for o in OV:
    if 'sfx' not in o: continue
    s = cache.setdefault(o['sfx'], None)
    if s is None: s = cache[o['sfx']] = wav(f"{SFX}\\{o['sfx']}.wav")
    i = int(round(o['at'] * SR)); j = min(total, i + len(s)); buf[i:j] += s[:j - i] * (0.7 if o['sfx'] == 'transition' else 1.0)
sf.write('episode_audio.wav', buf, SR, subtype='FLOAT'); del buf
print('samples', total, flush=True)
print('AUDIO_DONE', flush=True)   # loudness: scripts/loud.py
