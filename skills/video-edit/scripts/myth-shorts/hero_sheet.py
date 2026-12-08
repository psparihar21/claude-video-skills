"""hero_sheet.py -> check/hero.png: candidate cover frames per Short, from the long 4K video, inside the Short's own ranges but away from
the burned-in card (first 4 s of a myth) and the verdict stamp (-1 .. +2.5 s). One row per Short, 10 frames, labelled with the final time."""
import json, subprocess, sys, io; sys.path.insert(0, __import__("os").path.dirname(__file__))
from pathlib import Path
from PIL import Image, ImageDraw
from plan import M, SHORTS
W = Path(r"%USERPROFILE%\Videos\pipeline\GTA6-Myths\work-shorts"); SRC = r"%USERPROFILE%\Videos\pipeline\GTA6-Myths\UPLOAD\GTA6-Myths-final-4K.mp4"
ST = json.load(open(W / 'stamps.json'))
rows = []
for sid, slug, keys, _, _ in SHORTS:
    ts = []
    for k in keys:
        rs = M[k][3]; st = [e['a'] for e in ST if any(a <= e['a'] < b for a, b in rs)]
        ok = lambda t: t > rs[0][0] + 4 and not any(s - 1 < t < s + 2.5 for s in st)
        ts += [a + (b - a) * f for a, b in rs for f in (0.25, 0.75) if ok(a + (b - a) * f)]
    step = max(1, len(ts) // 10); ts = ts[::step][:10]
    row = []
    for t in ts:
        r = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-ss", f"{t:.2f}", "-i", SRC, "-frames:v", "1", "-vf", "scale=256:144",
                            "-f", "image2pipe", "-vcodec", "png", "-"], capture_output=True).stdout
        im = Image.open(io.BytesIO(r)).convert('RGB'); d = ImageDraw.Draw(im); d.rectangle((0, 0, 92, 14), fill=(0, 0, 0))
        d.text((2, 2), f"{sid} {t:.1f}", fill=(255, 255, 0)); row.append(im)
    rows.append(row); print(sid, len(row), flush=True)
sheet = Image.new('RGB', (10 * 256, len(rows) * 144), (30, 30, 30))
for y, row in enumerate(rows):
    for x, im in enumerate(row): sheet.paste(im, (x * 256, y * 144))
sheet.save(W / 'check' / 'hero.png'); print(W / 'check' / 'hero.png')
