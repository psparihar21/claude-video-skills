"""'Cutout' thumbnail (viral gaming pattern, 2026-12-02): graded action frame, big cut-out character with a
white sticker outline + black edge + coloured glow, chunky extruded title, optional stamp and arrow.
Rendered at 2x (2560x1440) and downscaled for clean edges.
usage: uv run --with pillow --with numpy python cutout.py brief.json"""
import json, sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageEnhance, ImageFilter
IMPACT = "C:/Windows/Fonts/impact.ttf"; S = 2; W, H = 1280 * S, 720 * S
rgb = lambda h: tuple(int(h.lstrip('#')[i:i + 2], 16) for i in (0, 2, 4))

def fill(im, box, w, h):
    im = im.crop(tuple(box)) if box else im
    s = max(w / im.width, h / im.height); im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    x, y = (im.width - w) // 2, (im.height - h) // 2
    return im.crop((x, y, x + w, y + h))

def grow(a, r):  # dilate an alpha mask by r px
    return a.filter(ImageFilter.MaxFilter(r * 2 + 1)) if r < 12 else grow(a.filter(ImageFilter.MaxFilter(23)), r - 11)

def text(d, xy, s, size, color, ex, rot_layer=None):
    f = ImageFont.truetype(IMPACT, size * S); sw = max(6, size // 13) * S
    for k in range(ex[1] * S, 0, -1): d.text((xy[0] + k, xy[1] + k), s, font=f, fill=rgb(ex[0]), stroke_width=sw, stroke_fill=rgb(ex[0]))
    d.text(xy, s, font=f, fill=rgb(color), stroke_width=sw, stroke_fill=(0, 0, 0))
    return d.textlength(s, font=f)

def stamp(bg, s, at, size, color, angle):
    f = ImageFont.truetype(IMPACT, size * S); pad = 18 * S
    w = int(ImageDraw.Draw(bg).textlength(s, font=f)) + 2 * pad; h = int(size * S * 1.25) + pad
    L = Image.new('RGBA', (w, h)); d = ImageDraw.Draw(L)
    d.rounded_rectangle((0, 0, w - 1, h - 1), 14 * S, fill=rgb(color) + (255,), outline=(255, 255, 255, 255), width=7 * S)
    d.text((pad, pad // 2), s, font=f, fill=(255, 255, 255), stroke_width=3 * S, stroke_fill=(0, 0, 0))
    L = L.rotate(angle, expand=True, resample=Image.BICUBIC); bg.alpha_composite(L, (at[0] * S, at[1] * S))

def arrow(bg, p0, p1, color, width):
    d = ImageDraw.Draw(bg); (x0, y0), (x1, y1) = [(a * S, b * S) for a, b in (p0, p1)]
    v = np.array([x1 - x0, y1 - y0], float); n = v / np.linalg.norm(v); o = np.array([-n[1], n[0]])
    tip = np.array([x1, y1], float); head = 70 * S; base = tip - n * head
    for grow_, c in ((9 * S, (0, 0, 0)), (0, rgb(color))):  # black edge first, colour on top
        d.line((x0, y0, *base), fill=c, width=width * S + 2 * grow_)
        t, b = tip + n * grow_ * 1.6, base - n * grow_ * 0.6
        d.polygon([tuple(t), tuple(b + o * (head * 0.8 + grow_)), tuple(b - o * (head * 0.8 + grow_))], fill=c)

def main(p):
    global W, H
    p = Path(p); b = json.loads(p.read_text(encoding='utf-8')); rel = lambda s: str((p.parent / s).resolve())
    OW, OH = b.get('size', [1280, 720]); W, H = OW * S, OH * S  # [1080, 1920] = Shorts / Reel cover (2026-12-05)
    g = b.get('grade', [1.15, 1.35, 1.05])
    bg = fill(Image.open(rel(b['art'])).convert('RGB'), b.get('art_box'), W, H)
    bg = ImageEnhance.Brightness(ImageEnhance.Color(ImageEnhance.Contrast(bg).enhance(g[0])).enhance(g[1])).enhance(g[2])
    if b.get('tint'):  # colour wash, e.g. ["#ff6a00", 0.18]
        bg = Image.blend(bg, Image.new('RGB', (W, H), rgb(b['tint'][0])), b['tint'][1])
    bg = bg.convert('RGBA')
    yy, xx = np.mgrid[0:H, 0:W]; vig = 1 - 0.55 * (((xx - W / 2) / (W / 1.2)) ** 2 + ((yy - H / 2) / (H / 1.2)) ** 2)
    bg = Image.fromarray((np.asarray(bg).astype(float) * np.clip(vig, 0.35, 1)[..., None]).clip(0, 255).astype('uint8'))
    c = b['cutout']; im = Image.open(rel(c['path'])).convert('RGBA')
    im = im.crop(im.getbbox()); h = int(c.get('height', 1.0) * H); im = im.resize((round(im.width * h / im.height), h), Image.LANCZOS)
    x = W - im.width + int(c.get('bleed_right', 30) * S) if c.get('x') is None else int(c['x'] * W)
    y = H - h if c.get('y') is None else int(c['y'] * S)  # y in 1x px, negative lifts the head
    a = im.split()[3]; canvas = lambda m: (lambda L: (L.paste(m, (x, y)), L)[1])(Image.new('L', (W, H), 0))
    A = canvas(a); white = grow(A, c.get('outline', 9) * S); black = grow(white, 4 * S)
    glow = grow(A, 30 * S).filter(ImageFilter.GaussianBlur(40 * S))
    if c.get('fade_left'):  # the generated image crops an arm at its left edge: fade it instead of outlining a hard cut
        ramp = np.clip((np.arange(W) - x) / (c['fade_left'] * im.width), 0, 1)[None, :]
        fade = lambda m: Image.fromarray((np.asarray(m) * ramp).astype('uint8'))
        A, white, black, glow = map(fade, (A, white, black, glow))
        im = Image.merge('RGBA', (*im.split()[:3], A.crop((x, y, x + im.width, y + im.height))))  # parts off the canvas come back empty: never shown
    bg.alpha_composite(Image.merge('RGBA', (*Image.new('RGB', (W, H), rgb(c.get('glow', '#d6ff3a'))).split(), glow.point(lambda v: v * 0.9))))
    bg.alpha_composite(Image.merge('RGBA', (*Image.new('RGB', (W, H), (0, 0, 0)).split(), black)))
    bg.alpha_composite(Image.merge('RGBA', (*Image.new('RGB', (W, H), (255, 255, 255)).split(), white)))
    L = Image.new('RGBA', (W, H)); L.paste(im, (x, y)); bg.alpha_composite(L)
    for a_ in b.get('arrows', []): arrow(bg, a_['from'], a_['to'], a_.get('color', '#ff2b2b'), a_.get('width', 26))
    for s in b.get('stamps', []): stamp(bg, s['text'], s['at'], s.get('size', 70), s.get('color', '#e8202a'), s.get('angle', 8))
    d = ImageDraw.Draw(bg); ex = b.get('extrude', ['#ff6246', 7])
    for line in b.get('title', []):
        xx_ = line.get('x', 30) * S
        if line.get('center'):  # centre the whole line (all parts) on the canvas
            f = ImageFont.truetype(IMPACT, line['size'] * S); xx_ = (W - sum(d.textlength(s, font=f) for s, _ in line['parts'])) / 2
        for s, col in line['parts']: xx_ += text(d, (xx_, line['y'] * S), s, line['size'], col, ex)
    out = rel(b['out']); img = bg.convert('RGB').resize((OW, OH), Image.LANCZOS); q = 93
    while True:
        img.save(out, quality=q, subsampling=0)
        if Path(out).stat().st_size < 2_000_000 or q <= 70: break
        q -= 4
    pw = 168 if OW > OH else 120  # phone size: home-feed thumbnail, or a Shorts shelf card
    ph = round(pw * OH / OW); img.resize((pw, ph), Image.LANCZOS).resize((pw * 3, ph * 3), Image.NEAREST).save(out.rsplit('.', 1)[0] + '_phone.png')
    print(out, Path(out).stat().st_size, 'bytes')

if __name__ == '__main__':
    main(sys.argv[1])
