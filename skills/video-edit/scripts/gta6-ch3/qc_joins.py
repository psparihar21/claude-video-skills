"""qc_joins.py P VIDEO : frames 0.25 s before and after every join (xf piece) of part P from VIDEO -> sheets/qcj_P_*.jpg (4 joins per row)."""
import json, subprocess, sys, io
from PIL import Image, ImageDraw, ImageFont
P, V = int(sys.argv[1]), sys.argv[2]
PC = json.load(open(f'p{P}_pieces.json')); J = [p for p in PC if p['kind'] == 'xf']
W, H = 240, 135; f = ImageFont.truetype('arialbd.ttf', 13); per = 40
def fr(t):
    b = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{t:.3f}', '-i', V, '-frames:v', '1', '-vf', f'scale={W}:{H}', '-f', 'image2pipe', '-c:v', 'png', '-'], capture_output=True).stdout
    return Image.open(io.BytesIO(b)).convert('RGB')
for s in range(0, len(J), per):
    chunk = J[s:s + per]; S = Image.new('RGB', (8 * W, -(-len(chunk) // 4) * H)); d = ImageDraw.Draw(S)
    for i, p in enumerate(chunk):
        for c, t in enumerate([p['out'] - 0.25, p['out'] + p['dur'] + 0.25]):
            x, y = ((i % 4) * 2 + c) * W, (i // 4) * H; S.paste(fr(t), (x, y))
            lab = f"#{s + i} {p['k']}>{p['k2']} {int(t // 3600)}:{int(t % 3600 // 60):02d}:{t % 60:04.1f}" if c == 0 else 'after'
            d.text((x + 3, y + 2), lab, fill='yellow', font=f, stroke_width=2, stroke_fill='black')
        d.line([((i % 4) * 2 * W, (i // 4) * H), ((i % 4) * 2 * W, (i // 4 + 1) * H)], fill='white', width=2)
    S.save(f'sheets/qcj_{P}_{s // per}.jpg', quality=82)
print(len(J), 'joins')
