"""rows.py OUT IDX... : one row per candidate span from menu_cand2.json: a-1, a+0.25, mid, b-0.25, b+0.5, b+1.5 (proxy frames)."""
import sys, json, subprocess, io
from PIL import Image, ImageDraw, ImageFont
M = json.load(open('menu_cand2.json')); out = sys.argv[1]; ids = [int(x) for x in sys.argv[2:]]
W, H = 240, 135; f = ImageFont.truetype('arialbd.ttf', 15)
S = Image.new('RGB', (6 * W, len(ids) * H)); d0 = ImageDraw.Draw(S)
def fr(k, t):
    b = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{max(0, t):.3f}', '-i', f'proxy_{k}.mp4', '-frames:v', '1', '-vf', f'scale={W}:{H}', '-f', 'image2pipe', '-c:v', 'png', '-'], capture_output=True).stdout
    try: return Image.open(io.BytesIO(b)).convert('RGB')
    except Exception: return Image.new('RGB', (W, H), (80, 0, 0))
for r, i in enumerate(ids):
    k, a, b, c = M[i]
    for j, t in enumerate([a - 1.0, a + 0.25, (a + b) / 2, b - 0.25, b + 0.5, b + 1.5]):
        im = fr(k, t); d = ImageDraw.Draw(im)
        d.text((3, 2), (f'#{i} {c} ' if j == 0 else '') + f"{int(t // 60)}:{t % 60:04.1f}", fill='yellow', font=f, stroke_width=2, stroke_fill='black')
        S.paste(im, (j * W, r * H))
S.save(out, quality=82); print(out)
