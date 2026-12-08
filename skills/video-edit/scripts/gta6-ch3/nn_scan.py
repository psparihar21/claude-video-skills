"""nn_scan.py K T0 : NudeNet on proxy_K.mp4 at 2 fps (640x360) -> nn_K.jsonl (t, [class, score, box in 640x360]) for every hit above 0.25."""
import sys, json, subprocess, numpy as np, os
os.environ.setdefault('OMP_NUM_THREADS', '4')
from nudenet import NudeDetector
k, t0 = int(sys.argv[1]), float(sys.argv[2]); W, H = 640, 360; fb = W * H * 3
d = NudeDetector()
p = subprocess.Popen(['ffmpeg', '-v', 'error', '-ss', str(t0), '-i', f'proxy_{k}.mp4', '-vf', f'fps=2,scale={W}:{H}', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], stdout=subprocess.PIPE, bufsize=fb * 4)
out = open(f'nn_{k}.jsonl', 'w'); i = 0
while True:
    raw = p.stdout.read(fb)
    if len(raw) < fb: break
    im = np.frombuffer(raw, np.uint8).reshape(H, W, 3); t = round(t0 + i / 2, 2); i += 1
    r = [(x['class'], round(float(x['score']), 3), [int(v) for v in x['box']]) for x in d.detect(im) if x['score'] > 0.25]
    if r: out.write(json.dumps([t, r]) + '\n')
    if i % 1000 == 0: out.flush(); print(k, i, flush=True)
out.close(); open(f'logs/nn_{k}.done', 'w').write(str(i))
