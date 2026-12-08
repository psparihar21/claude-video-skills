"""short_loud.py IN OUT : a brand-wrapped Short to -14 LUFS, true peak <= -1.5 dBTP measured on the AAC it writes; video stream copied.
Gain + 4x-oversampled limiter (same chain as loud.py, without its compressor: the long video's sound is already levelled)."""
import subprocess, sys, re
SRC, OUT = sys.argv[1], sys.argv[2]
def meas(p):
    o = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', p, '-map', '0:a', '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr
    return float(re.findall(r'I:\s+(-?[\d.]+) LUFS', o)[-1]), float(re.findall(r'Peak:\s+(-?[\d.]+) dBFS', o)[-1])
I0, _ = meas(SRC); gain, lim = -14.0 - I0, 0.75
for _ in range(6):
    af = f'volume={gain:.2f}dB,aresample=192000,alimiter=limit={lim:.3f}:attack=5:release=100:level=disabled,aresample=48000'
    subprocess.run(['ffmpeg', '-hide_banner', '-v', 'error', '-y', '-i', SRC, '-map', '0:v', '-map', '0:a', '-c:v', 'copy', '-af', af,
                    '-c:a', 'aac', '-b:a', '320k', '-movflags', '+faststart', OUT], check=True)
    I, tp = meas(OUT); print(f'gain {gain:+.2f} limit {lim:.3f} -> {I} LUFS {tp} dBTP', flush=True)
    if tp <= -1.5 and abs(I + 14) <= 0.3: break
    if abs(I + 14) > 0.3: gain += -14 - I
    else: lim *= 0.9
assert abs(I + 14) <= 0.5 and tp <= -1.5, 'loudness did not converge'
print('LOUD_OK', OUT, I, tp)
