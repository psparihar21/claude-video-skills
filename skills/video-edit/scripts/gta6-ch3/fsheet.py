"""fsheet.py OUT W C k:t [k:t ...] : sheet of proxy frames at exact source times (file k, seconds), labelled."""
import sys, subprocess, io
from PIL import Image, ImageDraw, ImageFont
out, W, C = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); H = W * 9 // 16
ts = [(int(a.split(':')[0]), float(a.split(':')[1])) for a in sys.argv[4:]]
f = ImageFont.truetype('arialbd.ttf', max(12, W // 14)); R = -(-len(ts) // C)
S = Image.new('RGB', (C * W, R * H))
for i, (k, t) in enumerate(ts):
    b = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{t:.3f}', '-i', f'proxy_{k}.mp4', '-frames:v', '1', '-vf', f'scale={W}:{H}', '-f', 'image2pipe', '-c:v', 'png', '-'], capture_output=True).stdout
    try: im = Image.open(io.BytesIO(b)).convert('RGB')
    except Exception: im = Image.new('RGB', (W, H), (60, 0, 0))
    d = ImageDraw.Draw(im); lab = f"{k} {int(t // 3600)}:{int(t % 3600 // 60):02d}:{t % 60:04.1f}" if t >= 3600 else f"{k} {int(t // 60)}:{t % 60:04.1f}"
    d.text((3, 2), lab, fill='yellow', font=f, stroke_width=2, stroke_fill='black'); S.paste(im, ((i % C) * W, (i // C) * H))
S.save(out, quality=85); print(out)
