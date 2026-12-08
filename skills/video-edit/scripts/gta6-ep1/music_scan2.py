"""PANNs CNN14 over the whole game track, each 3 s window (1 s hop) RMS-normalised to -20 dBFS first.
v1 scored the raw -28 LUFS game audio: PANNs misses quiet music, so 118 of 134 hits in the final were never processed.
Writes music_scan3.csv: t(centre), Music, Singing, Speech, window dBFS."""
import csv, subprocess, numpy as np
from panns_inference import AudioTagging, labels
SR = 32000; W = 3 * SR
p = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', 'game_only.wav', '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], stdout=subprocess.PIPE)
x = np.frombuffer(p.communicate()[0], np.float32)
at = AudioTagging(checkpoint_path=None, device='cpu'); iM, iS, iP = (labels.index(k) for k in ('Music', 'Singing', 'Speech'))
st = np.arange(0, len(x) - W, SR); rows = []
for b in range(0, len(st), 64):
    chunk = []; db = []
    for s in st[b:b + 64]:
        w = x[s:s + W]; r = float(np.sqrt((w ** 2).mean()) + 1e-9); d = 20 * np.log10(r); db.append(d)
        chunk.append(w * (10 ** ((-20 - d) / 20)) if d > -58 else w * 0)
    pr, _ = at.inference(np.stack(chunk).astype(np.float32))
    for s, q, d in zip(st[b:b + 64], pr, db): rows.append([round(s / SR + 1.5, 1), round(float(q[iM]), 3), round(float(q[iS]), 3), round(float(q[iP]), 3), round(d, 1)])
    if b % 1024 == 0: print(b, len(st), flush=True)
with open('music_scan3.csv', 'w', newline='') as f:
    w = csv.writer(f); w.writerow(['t', 'Music', 'Singing', 'Speech', 'dBFS']); w.writerows(rows)
print('SCAN2_DONE', len(rows), flush=True)
