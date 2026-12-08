import subprocess, numpy as np, json
a, b = 2700.0, 2812.0
r = subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(a), '-t', str(b - a), '-i', 'proxy_2.mp4', '-vf', 'scale=160:90,format=gray', '-f', 'rawvideo', '-'], capture_output=True).stdout
F = np.frombuffer(r, np.uint8).reshape(-1, 90, 160).astype(np.float32)
d = np.abs(np.diff(F, axis=0)).mean((1, 2))
med = np.array([np.median(d[max(0, i - 15):i + 15]) for i in range(len(d))])
cuts = [i + 1 for i in range(len(d)) if d[i] > max(12, 4 * med[i])]
shots = []; s = 0
for c in cuts + [len(F)]:
    if c - s >= 3: shots.append([round(a + s / 30, 3), round(a + c / 30, 3)])
    s = c
for x in shots: print(f"{int(x[0] // 60)}:{x[0] % 60:05.2f} - {int(x[1] // 60)}:{x[1] % 60:05.2f}  ({x[1] - x[0]:.2f}s)")
json.dump(shots, open('club_shots.json', 'w'))
