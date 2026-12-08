"""check_verdict.py [DIR] -> check/verdict.png: for every myth in every Short, frames at its verdict (vt-0.1, +0.3, +0.8, +1.5),
one row per myth (4 frames), two columns of rows, to spot a second stamp under the badge."""
import json, subprocess, sys, io
from pathlib import Path
from PIL import Image, ImageDraw
W = Path(r"%USERPROFILE%\Videos\pipeline\GTA6-Myths\work-shorts"); C = W / 'check'; C.mkdir(exist_ok=True)
D = Path(sys.argv[1]) if len(sys.argv) > 1 else W / 'out'
cells = []
for j in sorted((W / 'out').glob('short-??.json')):
    sid = j.stem[6:]; info = json.load(open(j))
    vid = next(D.glob(f'short-{sid}-*[!w].mp4'))
    for i, m in enumerate(info['myths']):
        if m['st'] is None: continue
        vt = info['T'][i] + m['st'] - 0.35
        row = []
        for t in (vt - 0.1, vt + 0.3, vt + 0.8, vt + 1.5):
            r = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-ss", f"{t:.2f}", "-i", str(vid), "-frames:v", "1", "-vf", "crop=2160:2540:0:1300,scale=160:-1",
                                "-f", "image2pipe", "-vcodec", "png", "-"], capture_output=True).stdout
            im = Image.open(io.BytesIO(r)).convert('RGB'); ImageDraw.Draw(im).text((3, 3), f"{sid} {m['k']} {t:.1f}", fill=(255, 0, 0)); row.append(im)
        cells.append(row)
h = cells[0][0].height; half = (len(cells) + 1) // 2
sheet = Image.new('RGB', (2 * 4 * 160 + 20, half * h), (40, 40, 40))
for n, row in enumerate(cells):
    for x, im in enumerate(row): sheet.paste(im, ((n // half) * (4 * 160 + 20) + x * 160, (n % half) * h))
sheet.save(C / 'verdict.png'); print(C / 'verdict.png', sheet.size, len(cells))
