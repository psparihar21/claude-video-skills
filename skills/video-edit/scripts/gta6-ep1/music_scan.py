"""PANNs CNN14 AudioSet tagging over a wav in 3 s windows (1 s hop). Writes per-second CSV of key class probabilities.
Usage: python music_scan.py in.wav out.csv"""
import sys, csv, subprocess, numpy as np, torch
from panns_inference import AudioTagging, labels
src, dst = sys.argv[1], sys.argv[2]
pcm = subprocess.run(["ffmpeg","-v","error","-i",src,"-ac","1","-ar","32000","-f","f32le","-"],capture_output=True,check=True).stdout
x = np.frombuffer(pcm, np.float32)
at = AudioTagging(checkpoint_path=None, device="cuda")
keys = ["Music","Speech","Singing","Musical instrument","Drum","Bass guitar","Hip hop music","Pop music","Rock music","Electronic music","Vehicle","Car","Gunshot, gunfire","Explosion","Siren","Silence","Laughter","Shout","Screaming"]
idx = [labels.index(k) for k in keys]
W, H, sr = 3, 1, 32000
starts = np.arange(0, max(1, len(x)/sr - W), H)
rows = []
B = 64
for b in range(0, len(starts), B):
    batch = np.stack([x[int(s*sr):int(s*sr)+W*sr] for s in starts[b:b+B]])
    clip, _ = at.inference(batch)
    for s, p in zip(starts[b:b+B], clip):
        rows.append([round(float(s)+W/2,1)] + [round(float(p[i]),3) for i in idx])
with open(dst, "w", newline="") as f:
    w = csv.writer(f); w.writerow(["t"]+keys); w.writerows(rows)
print("done", len(rows))
