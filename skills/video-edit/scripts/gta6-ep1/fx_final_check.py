"""New final vs the old one before it replaces it: same audio bytes, same length, same frames outside the effects (300 sampled points + both sides of every splice), clean decode."""
import json, subprocess, sys, numpy as np, random, re
from concurrent.futures import ThreadPoolExecutor
N, O = '../GTA6_EP1_final.new.mp4', '../GTA6_EP1_final.mp4'
def out(a): return subprocess.run(a, capture_output=True, text=True).stdout.strip()
md = [out(['ffmpeg', '-v', 'error', '-i', f, '-map', '0:a', '-c', 'copy', '-f', 'md5', '-']) for f in (N, O)]
print('audio', md, 'SAME' if md[0] == md[1] else 'DIFFERENT')
pr = [out(['ffprobe', '-v', 'error', '-select_streams', 'v', '-show_entries', 'stream=nb_frames,duration,width,height,codec_name,avg_frame_rate', '-of', 'csv=p=0', f]) for f in (N, O)]; print(pr)
X = json.load(open('fx.json')); eff = [(x['start'] + e['f0'], x['start'] + e['f1']) for x in X for w in x['windows'] for e in w['fx']]
pts = sorted({x['start'] + k + d for x in X for w in x['windows'] for k in (w['k0'], w['k1']) for d in (-2, -1, 0, 1)} | set(random.Random(1).sample(range(60, 193000), 200)))
pts = [p for p in pts if not any(a - 1 <= p <= b for a, b in eff) and 0 <= p < 193600]
def g(f, n):
    b = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{n / 30 + 0.005:.4f}', '-i', f, '-frames:v', '1', '-vf', 'scale=320:180:flags=area,format=gray', '-f', 'rawvideo', '-'], capture_output=True).stdout
    return np.frombuffer(b, np.uint8).astype(float)
def cmp(n):
    a, b = g(N, n), g(O, n); return n, (np.abs(a - b).mean() if a.size == b.size and a.size else 999)
with ThreadPoolExecutor(6) as ex: r = list(ex.map(cmp, pts))
bad = [(n, round(n / 30, 2), round(float(d), 1)) for n, d in r if d > 1.5]
print(len(r), 'frames compared; worst', round(float(max(d for _, d in r)), 2), 'bad', bad[:20])
e = subprocess.run(['ffmpeg', '-hide_banner', '-v', 'error', '-hwaccel', 'cuda', '-i', N, '-map', '0:v', '-f', 'null', '-'], capture_output=True, text=True).stderr
print('full decode errors:', len(e.splitlines()), e[:400])
print('FINAL_CHECK', 'PASS' if md[0] == md[1] and pr[0] == pr[1] and not bad and not e.strip() else 'FAIL')
