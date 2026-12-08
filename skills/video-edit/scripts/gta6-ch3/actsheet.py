"""peeksheet.py OUT PART N OFFSET: rows of 2 peaks, each 4 frames (t-1.2, t-0.4, t+0.3, t+1.2)."""
import sys, json, subprocess, io
from PIL import Image, ImageDraw, ImageFont
out, part, N, off = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4])
P = [p for p in json.load(open('action.json')) if p[5] == part][off:off + N]
W, H = 240, 135; f = ImageFont.truetype('arialbd.ttf', 14); R = -(-len(P) // 2)
S = Image.new('RGB', (8 * W, R * H))
for i, (k, t, j, pk, _x, _y) in enumerate(P):
    for c, dt in enumerate([-1.0, 0.0, 1.0, 2.0]):
        b = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{t + dt:.2f}', '-i', f'proxy_{k}.mp4', '-frames:v', '1', '-vf', f'scale={W}:{H}', '-f', 'image2pipe', '-c:v', 'png', '-'], capture_output=True).stdout
        im = Image.open(io.BytesIO(b)).convert('RGB'); d = ImageDraw.Draw(im)
        if c == 0: d.text((3, 2), f'#{off + i} {k} {int(t // 60)}:{t % 60:04.1f}', fill='yellow', font=f, stroke_width=2, stroke_fill='black')
        S.paste(im, (((i % 2) * 4 + c) * W, (i // 2) * H))
S.save(out, quality=82); print(out)

