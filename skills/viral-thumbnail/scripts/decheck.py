"""Canva's remove-background export comes back as an RGB PNG with a fake grey/white checkerboard baked in.
This turns it into a real transparent cut-out: big light-grey low-saturation islands = background.
usage: python decheck.py canva_export.png out.png [--keep-enclosed]   (numpy, scipy, pillow)
--keep-enclosed: only background that touches the image edge is removed. Use it when white/light clothing sits inside
the outline (GTA6 Ch3 Vice City art 2026-12-08: the white tank top and diamond necklace were cut out as "gaps").
Without it, enclosed light islands (gap between arm and neck) are removed too."""
import sys
import numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage as nd

def decheck(src, dst, P=20, keep_enclosed=False):
    im = np.asarray(Image.open(src).convert('RGB')).astype(int)
    mx, mn = im.max(2), im.min(2)
    bgish = np.pad((mn > 205) & (mx - mn < 22), P, constant_values=True)  # pad: closing eats the border otherwise
    bgj = nd.binary_closing(bgish, structure=np.ones((5, 5)))              # join the squares across their seams
    lab, n = nd.label(bgj); sizes = nd.sum(bgj, lab, range(1, n + 1))
    bg = np.isin(lab, [i + 1 for i, s in enumerate(sizes) if s > 6000])[P:-P, P:-P]  # also enclosed gaps (arm/neck)
    if keep_enclosed:   # keep only background islands connected to the border
        lab3, _ = nd.label(bg); edge = np.unique(np.concatenate([lab3[0], lab3[-1], lab3[:, 0], lab3[:, -1]]))
        bg = np.isin(lab3, edge[edge > 0])
    fg = ~bg; lab2, n2 = nd.label(fg); s2 = nd.sum(fg, lab2, range(1, n2 + 1)); fg = lab2 == (1 + int(np.argmax(s2)))
    fg = nd.binary_fill_holes(fg) & ~bg
    fg = nd.binary_erosion(nd.binary_opening(fg, iterations=3), iterations=1)
    assert 0.2 < fg.mean() < 0.95, f'subject share {fg.mean():.2f}: check the export by eye'
    out = Image.fromarray(im.astype('uint8')).convert('RGBA')
    out.putalpha(Image.fromarray((fg * 255).astype('uint8')).filter(ImageFilter.GaussianBlur(1.2)))
    out.save(dst)
    chk = Image.new('RGBA', out.size, (40, 160, 60, 255)); chk.alpha_composite(out)
    chk.convert('RGB').save(dst.rsplit('.', 1)[0] + '_check.jpg')  # look at this: no grey squares may remain
    return fg.mean()

if __name__ == '__main__':
    print('subject share', round(decheck(sys.argv[1], sys.argv[2], keep_enclosed='--keep-enclosed' in sys.argv), 3))
