"""psheet.py OUT VIDEO START STEP N [COLS] : sheet of N frames from VIDEO (output timeline, e.g. p1_preview.mp4) every STEP s from START, labelled h:mm:ss.s."""
import sys, subprocess, io
from concurrent.futures import ThreadPoolExecutor
from PIL import Image, ImageDraw, ImageFont
out, vid, t0, step, n = sys.argv[1], sys.argv[2], float(sys.argv[3]), float(sys.argv[4]), int(sys.argv[5])
C = int(sys.argv[6]) if len(sys.argv) > 6 else 8; W, H = 400, 225; R = -(-n // C)
f = ImageFont.truetype('arialbd.ttf', 26)
def grab(i):
    t = t0 + i * step
    b = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{t:.3f}', '-i', vid, '-frames:v', '1', '-vf', f'scale={W}:{H}', '-f', 'image2pipe', '-c:v', 'png', '-'], capture_output=True).stdout
    try: im = Image.open(io.BytesIO(b)).convert('RGB')
    except Exception: im = Image.new('RGB', (W, H), (60, 0, 0))
    ImageDraw.Draw(im).text((4, 2), f"{int(t // 3600)}:{int(t % 3600 // 60):02d}:{t % 60:04.1f}", fill='yellow', font=f, stroke_width=2, stroke_fill='black')
    return im
S = Image.new('RGB', (C * W, R * H))
with ThreadPoolExecutor(6) as ex:
    for i, im in enumerate(ex.map(grab, range(n))): S.paste(im, ((i % C) * W, (i // C) * H))
S.save(out, quality=85); print(out)
