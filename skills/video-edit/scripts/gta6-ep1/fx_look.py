import json, subprocess, io
from PIL import Image, ImageDraw
X = json.load(open('fx.json')); jobs = []
for x in X:
    for w in x['windows']:
        for e in w['fx']:
            f = fr = e['f0'] - w['k0']
            pts = [f + 45] if e['type'] == 'lt' else [f - 1, f + 12, e['f1'] - w['k0'] + 2]
            for k in pts: jobs.append((f"fx/seg/{x['id']}_{w['k0']}.mp4", max(0, min(k, w['k1'] - w['k0'] - 1)), e['type'], e['note']))
def g(j):
    b = subprocess.run(['ffmpeg', '-v', 'error', '-i', j[0], '-vf', f"select=eq(n\,{j[1]}),scale=640:-2", '-frames:v', '1', '-f', 'image2pipe', '-c:v', 'mjpeg', '-'], capture_output=True).stdout
    im = Image.open(io.BytesIO(b)); ImageDraw.Draw(im).text((6, 4), j[3].encode('ascii', 'replace').decode() + f' #{j[1]}', fill='yellow', stroke_width=2, stroke_fill='black', font_size=20); return im
for t, C in (('lt', 4), ('zoom', 3)):
    J = [j for j in jobs if j[2] == t]; S = Image.new('RGB', (640 * C, 360 * -(-len(J) // C)))
    for i, j in enumerate(J): S.paste(g(j), (640 * (i % C), 360 * (i // C)))
    S.save(f'fx/look_{t}.jpg', quality=85)
