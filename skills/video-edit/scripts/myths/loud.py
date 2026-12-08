"""episode_audio.wav -> episode_audio.m4a at -14 LUFS, TP <= -1.5 dBTP measured on the encoded AAC (gain + 4x oversampled limiter)."""
import re, subprocess
def meas(p):
    o = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', p, '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr
    return float(re.findall(r'I:\s+(-?[\d.]+) LUFS', o)[-1]), float(re.findall(r'Peak:\s+(-?[\d.]+) dBFS', o)[-1])
I0, _ = meas('episode_audio.wav'); gain = -14.0 - I0 + 4.3; lim = 0.63   # start near the last converged point (AAC overshoots ~2 dB above the limiter ceiling)
for _ in range(8):
    af = f'volume={gain:.2f}dB,aresample=192000,alimiter=limit={lim:.3f}:attack=5:release=100:level=disabled,aresample=48000'
    subprocess.run(['ffmpeg', '-hide_banner', '-v', 'error', '-y', '-i', 'episode_audio.wav', '-af', af, '-c:a', 'aac', '-b:a', '320k', 'episode_audio.m4a'], check=True)
    I, tp = meas('episode_audio.m4a'); print(f'gain {gain:+.2f} limit {lim:.2f} -> {I} LUFS {tp} dBTP', flush=True)
    if tp <= -1.5 and abs(I + 14) <= 0.3: break
    # fix both at once: fixing them one per pass used to see-saw and never converge
    if not -3.2 <= tp <= -1.5: lim = min(0.95, lim * 10 ** ((-2.2 - tp) / 20))   # also RAISE the ceiling when there is spare headroom, or extra gain only feeds the limiter
    if abs(I + 14) > 0.3: gain += -14 - I
assert abs(I + 14) <= 0.5 and tp <= -1.5, (I, tp)
print('LOUD_DONE', I, tp)
