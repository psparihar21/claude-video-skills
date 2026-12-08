"""mapnames.py: one crop of the map's objective panel (left 52% x top 62% of the frame) from the middle of each cut map span."""
import json, subprocess, io
from PIL import Image, ImageDraw, ImageFont
C = [c for c in json.load(open('cuts_auto.json')) if 'map' in c[3] and c[2] - c[1] > 2.5]
W, H = 500, 335; f = ImageFont.truetype('arialbd.ttf', 18)
for s in range(0, len(C), 12):
    S = Image.new('RGB', (3 * W, 4 * H)); d0 = ImageDraw.Draw(S)
    for i, (k, a, b, cls) in enumerate(C[s:s + 12]):
        t = a + 1.6
        r = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{t:.2f}', '-i', f'proxy_{k}.mp4', '-frames:v', '1', '-vf', 'crop=500:335:0:0', '-f', 'image2pipe', '-c:v', 'png', '-'], capture_output=True).stdout
        im = Image.open(io.BytesIO(r)).convert('RGB'); d = ImageDraw.Draw(im)
        d.text((200, 2), f"#{s + i} {k} {int(t // 60)}:{t % 60:04.1f}", fill='yellow', font=f, stroke_width=2, stroke_fill='black')
        S.paste(im, ((i % 3) * W, (i // 3) * H))
    S.save(f'sheets/mapn_{s // 12}.jpg', quality=90)
print(len(C))
