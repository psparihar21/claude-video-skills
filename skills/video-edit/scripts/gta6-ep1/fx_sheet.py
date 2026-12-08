"""Contact sheet of final-video frames: fx_sheet.py out.jpg t1 t2 ... (final seconds), labelled, 4 per row."""
import subprocess, sys, io
from concurrent.futures import ThreadPoolExecutor
from PIL import Image, ImageDraw
V = sys.argv[2] if sys.argv[1] == '-v' else r'..\GTA6_EP1_final.mp4'
args = sys.argv[3:] if sys.argv[1] == '-v' else sys.argv[1:]
def g(t):
    b = subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(t), '-i', V, '-frames:v', '1', '-vf', 'scale=640:-2', '-f', 'image2pipe', '-c:v', 'mjpeg', '-'], capture_output=True).stdout
    return Image.open(io.BytesIO(b))
ts = [float(x) for x in args[1:]]
with ThreadPoolExecutor(4) as ex: im = list(ex.map(g, ts))
C = 4; S = Image.new('RGB', (640 * C, 360 * -(-len(im) // C)))
for i, (t, x) in enumerate(zip(ts, im)):
    ImageDraw.Draw(x).text((6, 4), f'{t:.1f} = {int(t//3600)}:{int(t%3600//60):02d}:{t%60:04.1f}', fill='yellow', stroke_width=2, stroke_fill='black', font_size=22)
    S.paste(x, (640 * (i % C), 360 * (i // C)))
S.save(args[0], quality=85)
