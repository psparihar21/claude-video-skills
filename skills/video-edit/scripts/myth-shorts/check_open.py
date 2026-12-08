"""check_open.py -> check/open_A.png, open_B.png: per Short, frames at 1.0 / 2.0 (intro), 3.3 / 5.0 (card), 6.5 (title),
and for every later myth in a combo T+1.2 (card) and T+3.8 (title). One row per Short, 200 px wide frames, for a look by eye."""
import json, subprocess
from pathlib import Path
from PIL import Image, ImageDraw
W = Path(r"%USERPROFILE%\Videos\pipeline\GTA6-Myths\work-shorts"); C = W / 'check'; C.mkdir(exist_ok=True)
rows = []
for j in sorted((W / 'out').glob('short-??.json')):
    sid = j.stem[6:]; T = json.load(open(j))['T']
    vid = next((W / 'out').glob(f'short-{sid}-*[!w].mp4'))
    ts = [1.0, 2.0, 3.3, 5.0, 6.5] + [t for x in T[1:] for t in (x + 1.2, x + 3.8)]
    ims = []
    for t in ts:
        r = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-ss", f"{t:.2f}", "-i", str(vid), "-frames:v", "1", "-vf", "scale=200:-1", "-f", "image2pipe", "-vcodec", "png", "-"], capture_output=True).stdout
        im = Image.open(__import__('io').BytesIO(r)); ImageDraw.Draw(im).text((4, 4), f"{sid} {t:.1f}", fill=(255, 0, 0)); ims.append(im)
    rows.append(ims)
for name, part in (('A', rows[:9]), ('B', rows[9:])):
    w = max(len(r) for r in part) * 200; h = 356
    sheet = Image.new('RGB', (w, h * len(part)), (40, 40, 40))
    for y, r in enumerate(part):
        for x, im in enumerate(r): sheet.paste(im, (x * 200, y * h))
    sheet.save(C / f'open_{name}.png'); print(C / f'open_{name}.png', sheet.size)
