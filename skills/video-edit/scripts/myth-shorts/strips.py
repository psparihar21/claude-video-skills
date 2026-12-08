"""strips.py out.jpg "LABEL:a-b" ... -> one image, a 1-fps strip per window (9 tiles a row, time labels)"""
import subprocess, sys, numpy as np
from PIL import Image, ImageDraw, ImageFont
SRC = r"%USERPROFILE%\Videos\pipeline\GTA6-Myths\UPLOAD\GTA6-Myths-final-4K.mp4"; tw, th, cols = 170, 96, 10
F = ImageFont.truetype("arial.ttf", 15); rows = []
for spec in sys.argv[2:]:
    lab, rng, *st = spec.split(':'); a, b = map(float, rng.split('-')); n = int(b - a); stp = float(st[0]) if st else 1
    r = subprocess.run(["ffmpeg", "-nostdin", "-loglevel", "error", "-ss", str(a), "-t", str(n), "-i", SRC, "-vf", f"fps={1/stp},scale={tw}:{th}", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
    fr = np.frombuffer(r, np.uint8).reshape(-1, th, tw, 3)
    for i0 in range(0, len(fr), cols):
        row = Image.new('RGB', (cols * tw, th), (20, 20, 20)); d = ImageDraw.Draw(row)
        for j, f in enumerate(fr[i0:i0 + cols]):
            row.paste(Image.fromarray(f), (j * tw, 0)); d.text((j * tw + 2, 1), f"{lab} {a + (i0 + j) * stp:.0f}", font=F, fill=(255, 255, 0), stroke_width=2, stroke_fill=(0, 0, 0))
        rows.append(row)
img = Image.new('RGB', (cols * tw, th * len(rows) + 2 * len(rows)), (255, 0, 255))
for i, r in enumerate(rows): img.paste(r, (0, i * (th + 2)))
img.save(sys.argv[1], quality=85); print(sys.argv[1], img.size)
