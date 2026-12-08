"""subs.py OUT k:t ... : subtitle band from the ORIGINAL 1440p source (y 1235-1400, x 380-2180), stacked with labels."""
import sys, json, subprocess, io
from PIL import Image, ImageDraw, ImageFont
SRC = json.load(open('sources.json')); out = sys.argv[1]
ts = [(int(a.split(':')[0]), float(a.split(':')[1])) for a in sys.argv[2:]]
W, H = 1800, 165; f = ImageFont.truetype('arialbd.ttf', 22); S = Image.new('RGB', (W, H * len(ts)))
for i, (k, t) in enumerate(ts):
    r = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{t:.2f}', '-i', SRC[k], '-frames:v', '1', '-vf', 'crop=1800:165:380:1235', '-f', 'image2pipe', '-c:v', 'png', '-'], capture_output=True).stdout
    im = Image.open(io.BytesIO(r)).convert('RGB'); d = ImageDraw.Draw(im); d.text((4, 4), f"{k} {int(t // 60)}:{t % 60:04.1f}", fill='yellow', font=f, stroke_width=2, stroke_fill='black')
    S.paste(im, (0, i * H))
S.save(out, quality=90); print(out)
