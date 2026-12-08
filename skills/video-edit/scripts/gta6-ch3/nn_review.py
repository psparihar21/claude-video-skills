"""nn_review.py: cluster exposed-class hits (score > 0.3) inside the kept body; sheet of each cluster's best frame with boxes."""
import json, subprocess, io
from PIL import Image, ImageDraw, ImageFont
body = json.load(open('body.json'))
EXP = ('FEMALE_BREAST_EXPOSED', 'FEMALE_GENITALIA_EXPOSED', 'BUTTOCKS_EXPOSED', 'MALE_GENITALIA_EXPOSED', 'ANUS_EXPOSED')
C = []
for k in range(5):
    for l in open(f'nn_{k}.jsonl'):
        t, r = json.loads(l); hs = [x for x in r if x[0] in EXP and x[1] > 0.3]
        if not hs or not any(kk == k and a <= t <= b for kk, a, b in body): continue
        if C and C[-1]['k'] == k and t - C[-1]['b'] <= 4: C[-1]['b'] = t; C[-1]['n'] += 1; C[-1]['best'] = max(C[-1]['best'], (max(h[1] for h in hs), t, hs))
        else: C.append({'k': k, 'a': t, 'b': t, 'n': 1, 'best': (max(h[1] for h in hs), t, hs)})
print(len(C), 'clusters')
json.dump(C, open('nn_clusters.json', 'w'))
W, H = 480, 270; f = ImageFont.truetype('arialbd.ttf', 16); per = 16
for s in range(0, len(C), per):
    S = Image.new('RGB', (4 * W, 4 * H))
    for i, c in enumerate(C[s:s + per]):
        sc, t, hs = c['best']
        b = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{t:.2f}', '-i', f"proxy_{c['k']}.mp4", '-frames:v', '1', '-vf', f'scale={W}:{H}', '-f', 'image2pipe', '-c:v', 'png', '-'], capture_output=True).stdout
        im = Image.open(io.BytesIO(b)).convert('RGB'); d = ImageDraw.Draw(im)
        for cls, s2, (x, y, w, h) in hs: d.rectangle([x * 0.75, y * 0.75, (x + w) * 0.75, (y + h) * 0.75], outline='red', width=2); d.text((x * 0.75, y * 0.75 - 14), f"{cls.split('_')[0][:4]}{s2:.2f}", fill='red', font=f)
        d.text((3, 2), f"#{s + i} {c['k']} {int(t // 60)}:{t % 60:04.1f} n{c['n']} ({c['b'] - c['a']:.0f}s)", fill='yellow', font=f, stroke_width=2, stroke_fill='black')
        S.paste(im, ((i % 4) * W, (i // 4) * H))
    S.save(f'sheets/nn_{s // per}.jpg', quality=82)
print('sheets', -(-len(C) // per))
