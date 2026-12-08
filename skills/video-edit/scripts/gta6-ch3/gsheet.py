"""gsheet.py NAME K T... : 4x4 tiles 480x270 of proxy_K frames, grid every 120 proxy px (960x540 coords), labels."""
import sys, subprocess, io
from PIL import Image, ImageDraw, ImageFont
name, k = sys.argv[1], int(sys.argv[2]); ts = [float(x) for x in sys.argv[3:]]; W, H = 480, 270
f = ImageFont.truetype('arialbd.ttf', 18); g = ImageFont.truetype('arial.ttf', 11)
for s in range(0, len(ts), 16):
    im = Image.new('RGB', (4 * W, 4 * H)); d = ImageDraw.Draw(im)
    for j, t in enumerate(ts[s:s + 16]):
        b = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{t:.3f}', '-i', f'proxy_{k}.mp4', '-frames:v', '1', '-vf', f'scale={W}:{H}', '-f', 'image2pipe', '-c:v', 'png', '-'], capture_output=True).stdout
        x, y = j % 4 * W, j // 4 * H; im.paste(Image.open(io.BytesIO(b)).convert('RGB'), (x, y))
        for gx in range(120, 960, 120): d.line([(x + gx // 2, y), (x + gx // 2, y + H)], fill=(0, 255, 0), width=1); d.text((x + gx // 2 + 2, y + H - 14), str(gx), fill=(0, 255, 0), font=g)
        for gy in range(120, 540, 120): d.line([(x, y + gy // 2), (x + W, y + gy // 2)], fill=(0, 255, 0), width=1); d.text((x + 2, y + gy // 2 + 1), str(gy), fill=(0, 255, 0), font=g)
        d.rectangle([x, y, x + W - 1, y + H - 1], outline='white')
        d.text((x + 4, y + 2), f"{int(t // 60)}:{t % 60:05.2f}", fill='yellow', font=f, stroke_width=2, stroke_fill='black')
    im.save(f'sheets/{name}_{s // 16:02d}.jpg', quality=88)
print(name, len(ts))
