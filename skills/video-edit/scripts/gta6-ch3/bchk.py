import subprocess, io, sys
from PIL import Image, ImageDraw, ImageFont
W, H, C, R = 320, 180, 6, 6; f = ImageFont.truetype('arialbd.ttf', 14)
ts = [2726.0 + i * 0.5 for i in range(159)]
for s in range(0, len(ts), C * R):
    im = Image.new('RGB', (C * W, R * H)); d = ImageDraw.Draw(im)
    for j, t in enumerate(ts[s:s + C * R]):
        b = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{t - 2725.0:.3f}', '-i', 'club_blur.mp4', '-frames:v', '1', '-vf', f'scale={W}:{H}', '-f', 'image2pipe', '-c:v', 'png', '-'], capture_output=True).stdout
        x, y = j % C * W, j // C * H; im.paste(Image.open(io.BytesIO(b)).convert('RGB'), (x, y))
        d.text((x + 3, y + 2), f"{int(t // 60)}:{t % 60:04.1f}", fill='yellow', font=f, stroke_width=2, stroke_fill='black')
    im.save(f'sheets/bchk_{s // (C * R)}.jpg', quality=85)
