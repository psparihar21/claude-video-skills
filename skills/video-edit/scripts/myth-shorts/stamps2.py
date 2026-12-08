"""Busted (coral red) and half-true (sky blue) stamps in given windows -> appends to stamps.json"""
import subprocess, json, numpy as np
SRC = r"%USERPROFILE%\Videos\pipeline\GTA6-Myths\UPLOAD\GTA6-Myths-final-4K.mp4"; W = r"%USERPROFILE%\Videos\pipeline\GTA6-Myths\work-shorts"
WIN = {'M6': (435, 450), 'M12': (805, 848), 'M15': (1234, 1246), 'M21': (1720, 1738), 'M27': (2300, 2316), 'M35': (2876, 2886),
       'M37': (2950, 2975), 'M38': (3025, 3042), 'M13': (940, 971), 'M36': (2898, 2918)}
w, h, fps = 192, 108, 4; out = json.load(open(W + r"\stamps.json"))
for k, (a, b) in WIN.items():
    r = subprocess.run(["ffmpeg", "-nostdin", "-loglevel", "error", "-ss", str(a), "-t", str(b - a), "-i", SRC, "-vf", f"fps={fps},scale={w}:{h}", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
    fr = np.frombuffer(r, np.uint8).reshape(-1, h, w, 3)[:, int(h * .28):int(h * .52), int(w * .55):int(w * .92)].astype(int)
    R, G, B = fr[..., 0], fr[..., 1], fr[..., 2]
    red = ((R > 190) & (G < 120) & (B < 100) & (R - G > 100)).mean((1, 2)); blue = ((B > 200) & (R < 150) & (G > 150)).mean((1, 2))
    for kind, s in (('B', red), ('H', blue)):
        on = np.where(s > 0.08)[0]
        if len(on): print(k, kind, a + on[0] / fps, a + on[-1] / fps, round(float(s.max()), 2)); out.append(dict(k=kind, a=a + on[0] / fps, b=a + on[-1] / fps, myth=k))
json.dump(out, open(W + r"\stamps.json", 'w'))
