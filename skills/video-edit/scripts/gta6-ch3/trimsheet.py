"""trimsheet.py : one row per trim in trims.json, 6 frames spread across the part that would be removed."""
import json, subprocess, io
from PIL import Image, ImageDraw, ImageFont
T = json.load(open('trims.json')); W, H, R = 200, 112, 14; f = ImageFont.truetype('arialbd.ttf', 14)
def fr(k, t):
    b = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{t:.2f}', '-i', f'proxy_{k}.mp4', '-frames:v', '1', '-vf', f'scale={W}:{H}', '-f', 'image2pipe', '-c:v', 'png', '-'], capture_output=True).stdout
    return Image.open(io.BytesIO(b)).convert('RGB')
for s in range(0, len(T), R):
    S = Image.new('RGB', (6 * W, R * H)); d = ImageDraw.Draw(S)
    for r, (k, a, b) in enumerate(T[s:s + R]):
        for c in range(6):
            t = a + (b - a) * c / 5; S.paste(fr(k, t), (c * W, r * H))
            lab = (f"#{s + r} {k} {int(a // 3600)}:{int(a % 3600 // 60):02d}:{a % 60:04.1f} {b - a:.0f}s" if c == 0 else f"{int(t % 3600 // 60):02d}:{t % 60:04.1f}")
            d.text((c * W + 3, r * H + 2), lab, fill='yellow', font=f, stroke_width=2, stroke_fill='black')
    S.save(f'sheets/trim_{s // R}.jpg', quality=80)
print(len(T), 'trims')

