"""New final (original sound, nude shot cut) vs previous final: frames, picture before/after the cut, silence, loudness, A/V length, decode."""
import subprocess, re, sys, numpy as np
A, B = r'..\GTA6_EP1_final.mp4', r'..\GTA6_EP1_final.new.mp4'; CUT, GAP = 1286.0, 131/30
def sh(c): return subprocess.run(c, capture_output=True, text=True)
n = int(sh(['ffprobe', '-v', 'error', '-select_streams', 'v', '-count_packets', '-show_entries', 'stream=nb_read_packets', '-of', 'csv=p=0', B]).stdout.strip().strip(','))
d = [float(sh(['ffprobe', '-v', 'error', '-select_streams', s, '-show_entries', 'stream=duration', '-of', 'csv=p=0', B]).stdout.split()[0]) for s in 'va']
print('frames', n, 'want 193486; v/a dur', d, flush=True)
def fr(f, t): return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{t:.3f}', '-i', f, '-frames:v', '1', '-vf', 'scale=320:180,format=gray', '-f', 'rawvideo', '-'], capture_output=True).stdout, np.uint8).astype(float)
rng = np.random.default_rng(7); w = []
for t in sorted(list(rng.uniform(1, 6444, 140)) + [1284, 1285.9, 1286.1, 1288, 600, 635]):
    t = round(t * 30) / 30 + .01; s = t if t < CUT else t + GAP; w.append((round(float(np.abs(fr(A, s) - fr(B, t)).mean()), 2), round(t, 1)))
print('picture worst', sorted(w)[-5:], flush=True)
o = sh(['ffmpeg', '-hide_banner', '-nostats', '-i', B, '-vn', '-af', 'silencedetect=n=-60dB:d=2,ebur128=peak=true', '-f', 'null', '-']).stderr
sil = [(round(float(a), 1), round(float(b), 1)) for a, b in zip(re.findall(r'silence_start: ([\d.]+)', o), re.findall(r'silence_duration: ([\d.]+)', o))]
I, tp = re.findall(r'I:\s+(-?[\d.]+) LUFS', o)[-1], re.findall(r'Peak:\s+(-?[\d.]+) dBFS', o)[-1]
print('silences >=2s', len(sil), 'total', round(sum(x[1] for x in sil), 1), sil, '| LUFS', I, 'TP', tp, flush=True)
e = sh(['ffmpeg', '-v', 'error', '-hwaccel', 'cuda', '-i', B, '-f', 'null', '-']).stderr.strip(); print('decode errors:', e[:300] or 'none')
ok = n == 193486 and abs(d[0] - d[1]) < .05 and sorted(w)[-1][0] < 2 and not e and abs(float(I) + 14) <= 1 and float(tp) <= -1
print('ORIG_CHECK', 'PASS' if ok else 'FAIL'); sys.exit(not ok)
