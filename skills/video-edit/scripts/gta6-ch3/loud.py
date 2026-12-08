"""loud.py P: p{P}_audio.wav -> p{P}_audio.m4a at -14 LUFS, TP <= -1.5 dBTP measured on the encoded AAC.
Ch.3 game audio sits at about -29 LUFS with thousands of peaks squared off at -2 dBFS by the OBS limiter, so +15 dB of gain into a
limiter alone overshoots after AAC. Chain: compressor on the RAW mix (above -26 dBFS, 4:1, 5 ms / 150 ms: tames gunfire and
explosions, leaves dialogue and ambience alone) -> gain -> 4x-oversampled limiter. Gain and ceiling are nudged until both specs pass."""
import re, subprocess, sys
P = sys.argv[1]; SRC, OUT = f'p{P}_audio.wav', f'p{P}_audio.m4a'
COMP = 'acompressor=threshold=-26dB:ratio=4:attack=5:release=150:knee=6'
def meas(p, af=None):
    o = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', p, '-af', (af + ',' if af else '') + 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr
    return float(re.findall(r'I:\s+(-?[\d.]+) LUFS', o)[-1]), float(re.findall(r'Peak:\s+(-?[\d.]+) dBFS', o)[-1])
Ic, Pc = meas(SRC, COMP); print('after compressor', Ic, 'LUFS, peak', Pc, flush=True)
gain, lim = -14.0 - Ic + 0.3, 0.70
for _ in range(6):
    af = f'{COMP},volume={gain:.2f}dB,aresample=192000,alimiter=limit={lim:.3f}:attack=5:release=100:level=disabled,aresample=48000'
    subprocess.run(['ffmpeg', '-hide_banner', '-v', 'error', '-y', '-i', SRC, '-af', af, '-c:a', 'aac', '-b:a', '320k', OUT], check=True)
    I, tp = meas(OUT); print(f'gain {gain:+.2f} limit {lim:.3f} -> {I} LUFS {tp} dBTP', flush=True)
    if tp <= -1.5 and abs(I + 14) <= 0.3: break
    if abs(I + 14) > 0.3: gain += -14 - I
    elif I > -14.15: gain -= 0.25          # loud enough, peak a hair high: trim the gain, keep the ceiling
    else: lim = 0.63                       # moving the ceiling in small steps once jumped the AAC peak to +5 dBTP (Part 2, 0.661)
assert abs(I + 14) <= 0.5 and tp <= -1.5, (I, tp)
print('LOUD_DONE', I, tp)
