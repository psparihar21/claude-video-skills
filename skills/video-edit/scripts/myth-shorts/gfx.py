"""Overlay PNGs for the vertical myth Shorts (2160x3840 canvas, Pushpstation look: volt chip, white Impact with coral extrude).
title(): chip + 2-line question above the game frame. badge(): CONFIRMED / BUSTED / HALF TRUE under the frame. pills(): progress dots."""
from PIL import Image, ImageDraw, ImageFont
IMPACT = "C:/Windows/Fonts/impact.ttf"; W = 2160
VOLT, CORAL = (214, 255, 58), (255, 98, 70)
VC = {'C': ((18, 165, 56), 'CONFIRMED'), 'B': ((232, 32, 42), 'BUSTED'), 'H': ((47, 139, 255), 'HALF TRUE')}

def _wrap(d, text, f, maxw):
    words, lines, cur = text.split(), [], ''
    for w in words:
        t = (cur + ' ' + w).strip()
        if d.textlength(t, font=f) <= maxw or not cur: cur = t
        else: lines.append(cur); cur = w
    return lines + [cur]

def title(chip, text, out):
    im = Image.new('RGBA', (W, 640)); d = ImageDraw.Draw(im)
    fc = ImageFont.truetype(IMPACT, 96); cw = d.textlength(chip, font=fc) + 70
    d.rounded_rectangle(((W - cw) / 2, 0, (W + cw) / 2, 130), 26, fill=VOLT + (255,), outline=(0, 0, 0, 255), width=8)
    d.text((W / 2, 66), chip, font=fc, fill=(0, 0, 0), anchor='mm')
    for size in (160, 145, 130, 120):  # biggest size that fits in 2 lines
        f = ImageFont.truetype(IMPACT, size); lines = _wrap(d, text, f, W - 180)
        if len(lines) <= 2: break
    y = 175 + (2 - len(lines)) * size * 0.5
    for ln in lines:
        for k in range(14, 0, -2): d.text((W / 2 + k, y + k), ln, font=f, fill=CORAL, anchor='ma', stroke_width=12, stroke_fill=CORAL)
        d.text((W / 2, y), ln, font=f, fill=(255, 255, 255), anchor='ma', stroke_width=12, stroke_fill=(0, 0, 0))
        y += size * 1.08
    im.save(out)

def badge(v, out, centre=False):
    """centre=False: over the long video's half-cropped stamp (right of centre); True: centred (clean picture, no stamp to hide)."""
    col, txt = VC[v]; f = ImageFont.truetype(IMPACT, 200)
    d0 = ImageDraw.Draw(Image.new('RGBA', (10, 10))); tw = d0.textlength(txt, font=f)
    L = Image.new('RGBA', (int(tw) + 160, 300)); d = ImageDraw.Draw(L)
    d.rounded_rectangle((8, 8, L.width - 8, 292), 40, fill=col + (255,), outline=(255, 255, 255, 255), width=14)
    d.text((L.width / 2, 150), txt, font=f, fill=(255, 255, 255), anchor='mm', stroke_width=8, stroke_fill=(0, 0, 0))
    L = L.rotate(7, expand=True, resample=Image.BICUBIC)
    s = 1.32; L = L.resize((int(L.width * s), int(L.height * s)), Image.LANCZOS)  # big enough to cover the long video's half-cropped stamp
    x = (W - L.width) // 2 if centre else min(W - L.width, 1530 - L.width // 2)
    im = Image.new('RGBA', (W, 700)); im.alpha_composite(L, (x, (700 - L.height) // 2)); im.save(out)

def pills(verdicts, cur, out):
    """verdicts: list per myth of 'C'/'B'/'H'/None (None = not shown yet); cur = index of the myth playing."""
    n = len(verdicts); r = 70; gap = 70; total = n * 2 * r + (n - 1) * gap
    im = Image.new('RGBA', (W, 200)); d = ImageDraw.Draw(im); f = ImageFont.truetype(IMPACT, 96)
    for i, v in enumerate(verdicts):
        cx, cy = (W - total) / 2 + r + i * (2 * r + gap), 100
        box = (cx - r, cy - r, cx + r, cy + r)
        if v:
            d.ellipse(box, fill=VC[v][0] + (255,), outline=(255, 255, 255, 255), width=10)
            if v == 'C': d.line([(cx - 34, cy + 2), (cx - 8, cy + 30), (cx + 38, cy - 30)], fill=(255, 255, 255), width=18, joint='curve')
            elif v == 'B': [d.line(p, fill=(255, 255, 255), width=18) for p in ([(cx - 30, cy - 30), (cx + 30, cy + 30)], [(cx - 30, cy + 30), (cx + 30, cy - 30)])]
            else: d.text((cx, cy), '50%', font=ImageFont.truetype(IMPACT, 56), fill=(255, 255, 255), anchor='mm')
        else:
            d.ellipse(box, fill=(25, 25, 35, 230), outline=VOLT + (255,) if i == cur else (120, 120, 130, 255), width=12 if i == cur else 6)
            d.text((cx, cy), str(i + 1), font=f, fill=VOLT if i == cur else (150, 150, 160), anchor='mm')
    im.save(out)

def pin(text, out):
    """Location chip: volt pill with a black map pin and the place name, centred."""
    f = ImageFont.truetype(IMPACT, 120); im = Image.new('RGBA', (W, 240)); d = ImageDraw.Draw(im)
    tw = d.textlength(text, font=f); cw = tw + 300; x0 = (W - cw) / 2
    d.rounded_rectangle((x0, 20, x0 + cw, 220), 100, fill=VOLT + (255,), outline=(0, 0, 0, 255), width=10)
    px, py = x0 + 120, 100  # pin: circle head + point, white hole
    d.ellipse((px - 48, py - 58, px + 48, py + 38), fill=(0, 0, 0)); d.polygon([(px - 40, py + 6), (px + 40, py + 6), (px, py + 88)], fill=(0, 0, 0))
    d.ellipse((px - 18, py - 28, px + 18, py + 8), fill=VOLT)
    d.text((x0 + 200 + tw / 2, 120), text, font=f, fill=(0, 0, 0), anchor='mm')
    im.save(out)

if __name__ == '__main__':  # self-check: render one of each to look at
    title('GTA 6 MYTH #10', 'DOES THE GAS STATION EXPLODE?', 't_title.png'); badge('B', 't_badge.png'); pills(['C', 'B', None], 2, 't_pills.png')
