"""New final vs current final: same audio + frame count, pictures equal outside 9:56.5-10:46.7, different inside, full decode clean."""
import subprocess, numpy as np, sys
A, B = r'..\GTA6_EP1_final.mp4', r'..\GTA6_EP1_final.new.mp4'
def sh(c): return subprocess.run(c, capture_output=True, text=True)
md = [sh(['ffmpeg', '-v', 'error', '-i', f, '-map', '0:a', '-c', 'copy', '-f', 'md5', '-']).stdout.strip() for f in (A, B)]
fr = [sh(['ffprobe', '-v', 'error', '-select_streams', 'v', '-count_packets', '-show_entries', 'stream=nb_read_packets', '-of', 'csv=p=0', f]).stdout.strip().strip(',') for f in (A, B)]
print('audio same', md[0] == md[1], 'frames', fr, flush=True)
def fr_at(f, t): return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{t:.3f}', '-i', f, '-frames:v', '1', '-vf', 'scale=320:180,format=gray', '-f', 'rawvideo', '-'], capture_output=True).stdout, np.uint8).astype(float)
rng = np.random.default_rng(3); T = sorted(list(rng.uniform(1, 6450, 120)) + [594, 595.5, 596.3, 646.85, 647.5, 648, 650])
out, ins = [], []
for t in T:
    t = round(t * 30) / 30 + 0.01; d = float(np.abs(fr_at(A, t) - fr_at(B, t)).mean()); (ins if 596.45 < t < 646.72 else out).append((round(d, 2), round(t, 1)))
for t in (600, 610, 625, 630, 640): ins.append((round(float(np.abs(fr_at(A, t) - fr_at(B, t)).mean()), 2), t))
print('outside: n', len(out), 'worst', max(out), '| inside', ins, flush=True)
e = sh(['ffmpeg', '-v', 'error', '-hwaccel', 'cuda', '-i', B, '-f', 'null', '-']).stderr.strip()
print('decode errors:', e[:300] or 'none')
ok = md[0] == md[1] and fr[0] == fr[1] and max(out)[0] < 2 and min(ins)[0] > 2 and not e
print('CAM_CHECK', 'PASS' if ok else 'FAIL'); sys.exit(not ok)
