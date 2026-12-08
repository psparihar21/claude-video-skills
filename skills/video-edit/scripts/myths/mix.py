"""Full-length mix (source clock): voice chain on the mic + original game ducked -10 dB under speech -> audio/mix_full.wav.
Track 2 is game-only (checked: correlation with the mic 0.00), so no subtraction. Voice -16 LUFS (DeepFilterNet-cleaned mic), game -18 LUFS before ducking.
Speech = Whisper segments minus junk lines (same filter as myth_plan.py), 150 ms down / 400 ms up ramps."""
import json, re, subprocess, numpy as np, soundfile as sf
SR, BLK = 48000, 30 * 48000
JUNK = set('हुआ है कर दो करते हैं हुए सब्सक्राइब प्रस्तुति प्रस्तुत्र झाल अजय को करने के लिए कि प्रेम'.split())
def junk(s):
    w = re.sub(r'[^\w\s]', ' ', s['text']).split()
    return (len(w) <= 4 and all(x in JUNK for x in w)) or (s['lp'] < -1.0 and len(w) <= 3)
def I(path):
    o = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', path, '-af', 'ebur128', '-f', 'null', '-'], capture_output=True, text=True).stderr
    return float(re.findall(r'I:\s+(-?[\d.]+) LUFS', o)[-1])
def env(spans, t0, n, low, down, up):
    """gain curve: 1 outside spans, `low` inside, linear ramps (down before the span, up after)."""
    t = (t0 + np.arange(n)) / SR; g = np.ones(n, np.float32)
    for a, b in spans:
        if b + up < t[0] or a - down > t[-1]: continue
        r = np.clip(np.minimum((t - (a - down)) / down, ((b + up) - t) / up), 0, 1)
        g = np.minimum(g, 1 - (1 - low) * r.astype(np.float32))
    return g
speech = [[s['start'], s['end']] for s in json.load(open('transcript/segments.json', encoding='utf-8')) if not junk(s)]
# r5: ALSO duck on raw voice energy (VAD): Whisper mislabels some real lines as junk ("hua hai") and the game stayed loud there (23:00)
speech = sorted(speech + [list(r) for r in json.load(open('transcript/vad.json'))['regions']])
import os
if not os.path.exists('audio/voice.wav'):   # voice chain unchanged since r4: reuse it
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', 'audio/mic_clean.wav', '-af',
                    'highpass=f=80,equalizer=f=250:t=o:w=1:g=-2,equalizer=f=3000:t=o:w=1.2:g=2.5,deesser=i=0.4:m=0.5:f=0.5,'
                    'acompressor=threshold=-24dB:ratio=3:attack=10:release=150:makeup=3',
                    '-ar', '48000', '-ac', '1', '-c:a', 'pcm_f32le', 'audio/voice_pre.wav'], check=True)
    # level FIRST, then limit: the old order (limit at 0.8, then x3 gain) sent voice peaks to +7.7 dBFS and the final limiter squashed them
    vI0 = I('audio/voice_pre.wav')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', 'audio/voice_pre.wav', '-af', f'volume={-16 - vI0:.2f}dB,alimiter=limit=0.89:attack=3:release=80:level=disabled',
                    '-c:a', 'pcm_f32le', 'audio/voice.wav'], check=True)

# user 2026-12-01: game louder -> -18 LUFS (was -21) and ducked only -8 dB under speech (was -10)
vI, gI = I('audio/voice.wav'), I('audio/game.wav'); vg, gg = 10 ** ((-16 - vI) / 20), 10 ** ((-18 - gI) / 20)   # re-level after the limiter (limit 0.5 had cost 4.5 dB)
D = 10 ** (-8 / 20)
print(f'voice {vI:.1f} LUFS -> x{vg:.2f}, game {gI:.1f} LUFS -> x{gg:.2f}', flush=True)
# r5 adaptive duck (user: game too loud under the voice at 23:00 and 34:35): on top of the fixed -8 dB, while he talks the game's
# 50 ms level is held at least 12 dB under his median speech level (extra cut up to -12 dB, 60 ms attack / 400 ms release).
FR = SR // 20
def frames_db(path, gain):
    out = []
    with sf.SoundFile(path) as f:
        while True:
            x = f.read(FR * 1200, dtype='float32')
            if not len(x): break
            x = x.mean(1) if x.ndim == 2 else x; n = len(x) // FR
            out.append(20 * np.log10(np.sqrt((x[:n * FR].reshape(n, FR) ** 2).mean(1)) * gain + 1e-9))
    return np.concatenate(out)
g_db, v_db = frames_db('audio/game.wav', gg), frames_db('audio/voice.wav', vg); n = min(len(g_db), len(v_db)); g_db, v_db = g_db[:n], v_db[:n]
ft = (np.arange(n) + 0.5) / 20
talk = np.zeros(n, bool)
for a, b in speech: talk[int(a * 20):int(b * 20) + 1] = True
vref = np.median(v_db[talk & (v_db > -60)])
fixed = np.ones(n, np.float32)
for a, b in speech: fixed[max(0, int((a - 0.15) * 20)):int((b + 0.4) * 20) + 1] = D
gsm = 10 * np.log10(np.convolve(10 ** ((g_db + 20 * np.log10(fixed)) / 10), np.ones(6) / 6, 'same') + 1e-12)   # 300 ms power average
extra = np.where(talk, np.clip((vref - 12) - gsm, -12, 0), 0.0)
from scipy.ndimage import minimum_filter1d, uniform_filter1d
extra = uniform_filter1d(minimum_filter1d(extra, 9), 4)   # hold the deepest cut +-200 ms, then smooth (no pumping)
print(f'adaptive duck: voice median {vref:.1f} dB, extra cut on {np.mean(extra < -1) * 100:.1f}% of frames, deepest {extra.min():.1f} dB', flush=True)
EX = 10 ** (extra / 20)
with sf.SoundFile('audio/game.wav') as gin, sf.SoundFile('audio/voice.wav') as vin, sf.SoundFile('audio/mix_full.wav', 'w', SR, 2, 'FLOAT', format='RF64') as out:
    t0 = 0
    while True:
        g = gin.read(BLK, dtype='float32'); m = len(g)
        if not m: break
        v = vin.read(m, dtype='float32'); v = np.pad(v, (0, m - len(v))) if len(v) < m else v
        ex = np.interp((t0 + np.arange(m)) / SR, ft, EX[:n] if len(EX) else np.ones(n)).astype(np.float32)
        out.write(g * (gg * env(speech, t0, m, D, 0.15, 0.4) * ex)[:, None] + (v * vg)[:, None]); t0 += m
print('MIX_DONE', flush=True)

