"""Episode audio from mix_full.wav following pieces.json, sample-exact to the video (1600 samples per frame).
xf pieces = constant-power crossfade (2 frames = 67 ms); cold-open cuts get 20 ms fades; intro/thanks get the brand SFX;
end screen takes templates/outro.mp4 audio. Then two-pass loudnorm to -14 LUFS / TP -1.5 and AAC 320k -> episode_audio.m4a."""
import json, re, subprocess, numpy as np, soundfile as sf
SR, FPS = 48000, 30; SPF = SR // FPS
T = r"%USERPROFILE%\Videos\pipeline\GTA6-Ep1\templates"
mix = sf.SoundFile('mix_full2.wav')
def rd(a, n):
    mix.seek(int(round(a * SR))); x = mix.read(n, dtype='float32')
    return np.pad(x, ((0, n - len(x)), (0, 0))) if len(x) < n else x
def wav(path, start=0.0, dur=None):
    args = ['ffmpeg', '-v', 'error', '-ss', str(start), '-i', path] + (['-t', str(dur)] if dur else []) + ['-ar', str(SR), '-ac', '2', '-f', 'f32le', '-']
    return np.frombuffer(subprocess.run(args, capture_output=True, check=True).stdout, np.float32).reshape(-1, 2)
def place(buf, x, at):
    i = int(at * SR); j = min(len(buf), i + len(x)); buf[i:j] += x[:j - i]
def fades(x, f=int(0.02 * SR)):
    r = np.linspace(0, 1, f, dtype=np.float32)[:, None]; x[:f] *= r; x[-f:] *= r[::-1]; return x

P = json.load(open('pieces.json')); total = 0
sink = sf.SoundFile('episode_audio.wav', 'w', SR, 2, 'FLOAT')   # streamed: keeps RAM low
for p in P:
    n = round(p['dur'] * FPS) * SPF; k = p['kind']
    if k in ('src', 'menu'):
        x = rd(p['a'], n); x = fades(x) if p.get('cold') else x
        if p.get('xfa'):   # 0.4 s audio crossfade over a straight picture cut
            f = int(0.4 * SR); w = np.linspace(0, np.pi / 2, f, dtype=np.float32)[:, None]; x[:f] = rd(prev_b, f) * np.cos(w) + x[:f] * np.sin(w)
    elif k == 'xf':
        A, B = rd(p['a'], n), rd(p['a2'], n); w = np.sin(np.linspace(0, np.pi / 2, n, dtype=np.float32))[:, None]
        x = A * np.cos(np.linspace(0, np.pi / 2, n, dtype=np.float32))[:, None] + B * w
    elif k == 'intro':
        x = rd(p['a'], n) * 0.4; place(x, wav(f'{T}\\hf\\intro_long.wav'), 0); place(x, wav(f'{T}\\hf\\transition.wav'), 2.9)
    elif k == 'thanks':
        x = rd(p['a'], n) * np.linspace(1, 0.3, n, dtype=np.float32)[:, None]; place(x, wav(f'{T}\\hf\\transition.wav'), 0)
    elif k == 'endscreen':
        x = wav(f'{T}\\outro.mp4', p['a'], p['dur']); x = np.pad(x, ((0, max(0, n - len(x))), (0, 0)))[:n]
    sink.write(x.astype(np.float32)); total += len(x); prev_b = p['b']
sink.close()
print('samples', total, 'frames', total / SPF, flush=True)
# game transients reach +7 dBFS after levelling: limit peaks first (5 ms attack, 150 ms release) so loudnorm stays linear (no pumping)
subprocess.run(['ffmpeg', '-hide_banner', '-v', 'error', '-y', '-i', 'episode_audio.wav', '-af', 'alimiter=limit=0.42:attack=5:release=150:level=disabled',
                '-c:a', 'pcm_f32le', 'episode_lim.wav'], check=True)
o = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', 'episode_lim.wav', '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json', '-f', 'null', '-'], capture_output=True, text=True).stderr
m = json.loads(re.search(r'\{[^{}]*"input_i"[^{}]*\}', o).group(0))
base = (f"loudnorm=I=-13.8:TP=-1.5:LRA=11:measured_I={m['input_i']}:measured_TP={m['input_tp']}:measured_LRA={m['input_lra']}"
        f":measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true,aresample=192000,alimiter=limit=%.3f:attack=1:release=50:level=disabled,aresample=48000")
for lim in (0.70, 0.62, 0.55, 0.48, 0.42):   # AAC overshoots the limiter, so measure the ENCODED file and tighten until it passes
    subprocess.run(['ffmpeg', '-hide_banner', '-v', 'error', '-y', '-i', 'episode_lim.wav', '-af', base % lim, '-ar', '48000', '-c:a', 'aac', '-b:a', '320k', 'episode_audio.m4a'], check=True)
    o = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', 'episode_audio.m4a', '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr
    I = float(re.findall(r'I:\s+(-?[\d.]+) LUFS', o)[-1]); tp = float(re.findall(r'Peak:\s+(-?[\d.]+) dBFS', o)[-1])
    print('limit', lim, 'encoded', I, 'LUFS', tp, 'dBTP', flush=True)
    if tp <= -1.2: break
assert tp <= -1.0 and -15 <= I <= -13, (I, tp)
print('AUDIO_ASSEMBLED', I, tp, flush=True)
