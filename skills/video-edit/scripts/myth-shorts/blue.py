"""Full-frame cobalt brand transitions / stings in the 4K final -> blue.json [[a, b], ...] (8 fps scan)."""
import subprocess, json, numpy as np
SRC = r"%USERPROFILE%\Videos\pipeline\GTA6-Myths\UPLOAD\GTA6-Myths-final-4K.mp4"; W = r"%USERPROFILE%\Videos\pipeline\GTA6-Myths\work-shorts"
w, h, fps = 96, 54, 8
p = subprocess.Popen(["ffmpeg", "-nostdin", "-loglevel", "error", "-hwaccel", "cuda", "-hwaccel_output_format", "cuda", "-i", SRC,
     "-vf", f"fps={fps},scale_cuda={w}:{h},hwdownload,format=nv12,format=rgb24", "-f", "rawvideo", "-"], stdout=subprocess.PIPE)
n = w * h * 3; on = []
while True:
    b = p.stdout.read(n)
    if len(b) < n: break
    f = np.frombuffer(b, np.uint8).reshape(h, w, 3).astype(int)
    on.append(((f[..., 2] > 140) & (f[..., 0] < 80) & (f[..., 1] < 120)).mean() > 0.35)
iv, s = [], None
for i, x in enumerate(on + [False]):
    if x and s is None: s = i
    if not x and s is not None: iv.append([round(s / fps - 0.07, 2), round(i / fps + 0.07, 2)]); s = None
json.dump(iv, open(W + r"\blue.json", 'w')); print(len(iv), iv[:60])
