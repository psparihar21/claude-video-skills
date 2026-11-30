"""Bold 'first episode' thumbnail (top-creator pattern): bright action frame, slanted face panel right, title bar top, huge #N bottom-left.
usage: uv run --with pillow python bold.py brief.json"""
import json, sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageEnhance
IMPACT = "C:/Windows/Fonts/impact.ttf"; W, H = 1280, 720
rgb = lambda h: tuple(int(h.lstrip('#')[i:i + 2], 16) for i in (0, 2, 4))

def fill(im, box, w, h):  # crop box, then cover-resize to w x h
    im = im.crop(tuple(box)) if box else im
    s = max(w / im.width, h / im.height); im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    x, y = (im.width - w) // 2, (im.height - h) // 2
    return im.crop((x, y, x + w, y + h))

def text(d, xy, s, size, color, ex):
    f = ImageFont.truetype(IMPACT, size)
    for k in range(ex[1], 0, -1): d.text((xy[0] + k, xy[1] + k), s, font=f, fill=rgb(ex[0]), stroke_width=max(6, size // 14), stroke_fill=rgb(ex[0]))
    d.text(xy, s, font=f, fill=rgb(color), stroke_width=max(6, size // 14), stroke_fill=(0, 0, 0))
    return d.textlength(s, font=f)

def main(p):
    p = Path(p); b = json.loads(p.read_text(encoding='utf-8')); rel = lambda s: str((p.parent / s).resolve())
    g = b.get('grade', [1.1, 1.25, 1.05])  # contrast, colour, brightness
    bg = fill(Image.open(rel(b['art'])).convert('RGB'), b.get('art_box'), W, H)
    bg = ImageEnhance.Brightness(ImageEnhance.Color(ImageEnhance.Contrast(bg).enhance(g[0])).enhance(g[1])).enhance(g[2])
    fp = b.get('face')
    if fp:  # slanted panel on the right with a coloured edge
        x0, sl = fp.get('x', 860), fp.get('slant', 70)
        face = fill(Image.open(rel(fp['path'])).convert('RGB'), fp.get('box'), W - x0 + sl, H)
        face = ImageEnhance.Color(ImageEnhance.Contrast(face).enhance(g[0])).enhance(g[1])
        m = Image.new('L', (W, H), 0); ImageDraw.Draw(m).polygon([(x0, 0), (W, 0), (W, H), (x0 - sl, H)], fill=255)
        layer = Image.new('RGB', (W, H)); layer.paste(face, (x0 - sl, 0))
        e = fp.get('edge', 12); ImageDraw.Draw(bg).polygon([(x0 - e, 0), (W, 0), (W, H), (x0 - sl - e, H)], fill=rgb(fp.get('edge_color', '#ffffff')))
        bg = Image.composite(layer, bg, m)
    d = ImageDraw.Draw(bg); ex = b.get('extrude', ['#ff6246', 6])
    for line in b.get('title', []):  # each line: {"y":..,"size":..,"x":..,"parts":[[text,color],...]}
        x = line.get('x', 28)
        for s, c in line['parts']: x += text(d, (x, line['y']), s, line['size'], c, ex)
    n = b.get('number')
    if n: text(d, (n.get('x', 30), n.get('y', 470)), n['text'], n.get('size', 230), n.get('color', '#ffffff'), ex)
    out = rel(b['out']); q = 92
    while True:
        bg.save(out, quality=q, subsampling=0)
        if Path(out).stat().st_size < 2_000_000 or q <= 70: break
        q -= 4
    bg.resize((168, 94), Image.LANCZOS).resize((504, 282), Image.NEAREST).save(out.rsplit('.', 1)[0] + '_phone.png')
    print(out, Path(out).stat().st_size, 'bytes')

if __name__ == '__main__':
    main(sys.argv[1])
