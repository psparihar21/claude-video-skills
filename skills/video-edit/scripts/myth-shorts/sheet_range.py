"""sheet_range.py NAME A B STEP -> check/range_NAME.png: long-video frames every STEP s from A to B (320 px wide, time stamped), 8 per row."""
import subprocess, sys, io
from pathlib import Path
from PIL import Image, ImageDraw
SRC = r"%USERPROFILE%\Videos\pipeline\GTA6-Myths\UPLOAD\GTA6-Myths-final-4K.mp4"; C = Path(r"%USERPROFILE%\Videos\pipeline\GTA6-Myths\work-shorts\check")
name, a, b, step = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]), float(sys.argv[4])
r = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-ss", str(a), "-t", str(b - a), "-i", SRC, "-vf", f"fps=1/{step},scale=320:180",
                    "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
n = len(r) // (320 * 180 * 3); cols = 8; rows = (n + cols - 1) // cols
sheet = Image.new('RGB', (cols * 320, rows * 180))
for i in range(n):
    im = Image.frombytes('RGB', (320, 180), r[i * 320 * 180 * 3:(i + 1) * 320 * 180 * 3]); d = ImageDraw.Draw(im)
    d.rectangle((0, 0, 70, 16), fill=(0, 0, 0)); d.text((3, 2), f"{a + i * step:.1f}", fill=(255, 255, 0))
    sheet.paste(im, ((i % cols) * 320, (i // cols) * 180))
sheet.save(C / f"range_{name}.png"); print(C / f"range_{name}.png", n)
