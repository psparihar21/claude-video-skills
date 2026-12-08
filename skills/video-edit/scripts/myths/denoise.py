"""mic.wav -> audio/mic_clean.wav with DeepFilterNet3 (voice-enhance engine), attenuation capped at 18 dB so the voice is
cleaned "a little" without warble. 4.5 h is too big for one pass: 600 s chunks with 2 s overlap, joined with 50 ms crossfades."""
import os, subprocess, numpy as np, soundfile as sf
DF = os.path.expanduser(r'~\.deepfilter-venv\Scripts\deepFilter.exe')
SR, CH, OV = 48000, 600, 2
T = 'audio/dfn'; os.makedirs(T + '/o', exist_ok=True)
info = sf.info('audio/mic.wav'); n = info.frames
starts = list(range(0, n, CH * SR)); files = []
for i, s in enumerate(starts):
    a = max(0, s - OV * SR); b = min(n, s + CH * SR + OV * SR)
    x, _ = sf.read('audio/mic.wav', start=a, stop=b, dtype='float32')
    p = f'{T}/c{i:03d}.wav'; sf.write(p, x if x.ndim == 1 else x.mean(1), SR, 'FLOAT'); files.append((p, s, a))
subprocess.run([DF, '--atten-lim', '18', '--output-dir', T + '/o'] + [p for p, _, _ in files], check=True,
               env={**os.environ, 'PYTHONWARNINGS': 'ignore'}, stdout=subprocess.DEVNULL)
out = np.zeros(n, np.float32); F = int(0.05 * SR); ramp = np.linspace(0, 1, F, dtype=np.float32)
for p, s, a in files:
    y, sr = sf.read(f"{T}/o/{os.path.basename(p)[:-4]}_DeepFilterNet3.wav", dtype='float32')
    assert sr == SR, sr
    e = min(n, s + CH * SR); seg = y[s - a: s - a + (e - s)]
    if s > 0:   # crossfade 50 ms into the previous chunk's tail (both cover this stretch thanks to the overlap)
        prev = y[s - a - F: s - a]; out[s - F:s] = out[s - F:s] * (1 - ramp) + prev * ramp
    out[s:s + len(seg)] = seg
sf.write('audio/mic_clean.wav', out, SR, 'FLOAT', format='RF64' if n * 4 > 4e9 else 'WAV')
print('DENOISE_DONE', n / SR / 3600, 'h')
