import numpy as np, subprocess, io
from PIL import Image
b = subprocess.run(['ffmpeg', '-v', 'error', '-ss', '1635.2', '-i', 'proxy_0.mp4', '-frames:v', '1', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True).stdout
f = np.frombuffer(b, np.uint8).reshape(540, 960, 3).astype(int)
r, g, bl = f[..., 0], f[..., 1], f[..., 2]
m = (r > 170) & (bl > 120) & (g < 120) & (r - g > 80)
ys, xs = np.nonzero(m); print('pink px', m.sum(), 'y', ys.min() if len(ys) else None, ys.max() if len(ys) else None, 'x', xs.min() if len(xs) else None, xs.max() if len(xs) else None)
print('median colour', np.median(f[m], 0) if m.sum() else None)
Image.fromarray((m * 255).astype(np.uint8)).save('sheets/pinkmask.png')
