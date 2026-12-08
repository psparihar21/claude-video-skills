"""make_ch3_covers.py [NAME ...] -> UPLOAD/Shorts/<n> <name> - cover.jpg (1080x1920) + Part 2 long thumbnails with the shocked art.
Viral-thumbnail cutout layout: a 9:16 slice of the Short's hero frame (taken from the 1440p recording at the same moment),
2-line Impact title, a chip, and one of the user's AI characters (5 poses, mirrored copies count as their own variant:
every cover differs in frame, title, chip colour and pose/side). Canva credits ran out on 2026-12-08, so no more poses."""
import json, subprocess, sys, importlib.util
from pathlib import Path
from PIL import Image, ImageOps
W = Path(__file__).resolve().parent; WORK = W.parent.parent; UP = WORK.parent / 'UPLOAD'
SK = Path.home() / '.claude/skills/viral-thumbnail'
spec = importlib.util.spec_from_file_location('cutout', SK / 'scripts/cutout.py'); cutout = importlib.util.module_from_spec(spec); spec.loader.exec_module(cutout)
SRC = json.load(open(WORK / 'sources.json'))
POSE = {'vicecity': 'me_vc_cut.png', 'shock': 'me_shock.png', 'race': 'me_race.png', 'hawaii': 'me_hawaii.png', 'gold': 'me_gold.png'}
V, WH = '#d6ff3a', '#ffffff'
# name: (n, part, hero time on the final timeline, crop centre x, title lines, pose, mirrored, chip colour)
C = {
 'race':      ('01', 1, 3959.0, .5, [('LAST TO', WH), ('FIRST!', V)], 'race', False, '#7b2cff'),
 'roof':      ('02', 1, 3754.5, .55, [('CAR ON', WH), ('A ROOF?!', V)], 'hawaii', False, '#e8202a'),
 'pawn':      ('03', 1, 6832.0, .42, [('PAWN SHOP', WH), ('HOLD-UP', V)], 'gold', False, '#12a538'),
 'excavator': ('04', 1, 3290.0, .5, [('SHE BROUGHT', WH), ('AN EXCAVATOR', V)], 'shock', False, '#ff7a00'),
 'jewelry':   ('05', 1, 7456.0, .5, [('JEWELRY', WH), ('STORE HIT', V)], 'vicecity', True, '#1e6bff'),
 'wasted':    ('06', 1, 5507.5, .5, [('2 CRASHES', WH), ('1 WASTED', V)], 'hawaii', True, '#111522'),
 'raul':      ('07', 2, 5323.0, .5, [('STOLEN', WH), ('MUSCLE CAR', V)], 'race', True, '#e8202a'),
 'lab':       ('08', 2, 3990.0, .4, [('TRY #1', WH), ('WASTED', V)], 'shock', True, '#7b2cff'),
 'necklace':  ('09', 2, 477.5, .45, [('I TOLD YOU', WH), ('I SHOULD DRIVE', V)], 'vicecity', False, '#ff3df0'),
 'port':      ('10', 2, 2802.0, .5, [('SUPERCAR', WH), ('HEIST', V)], 'race', False, '#1e6bff'),
 'jeep':      ('11', 2, 2290.0, .5, [('JEEP', WH), ('FLIPPED!', V)], 'hawaii', False, '#ff7a00'),
 'donovan':   ('12', 2, 646.0, .5, [('LOSE THE', WH), ('COPS', V)], 'gold', True, '#12a538'),
}
SLUG = {'race': 'street race', 'roof': 'highway to rooftop', 'pawn': 'pawn shop hold-up', 'excavator': 'excavator', 'jewelry': 'jewelry store hit',
        'wasted': 'jason wasted', 'raul': 'car for raul', 'lab': 'drug lab', 'necklace': 'i told you i should drive', 'port': 'supercar heist',
        'jeep': 'jeep flipped', 'donovan': 'lose the cops'}

def src_at(part, t):   # final-timeline second -> (recording, second) through the part's pieces
    for p in json.load(open(WORK / f'p{part}_pieces.json')):
        if p['kind'] == 'src' and not p.get('cold') and p['out'] <= t < p['out'] + p['dur']: return SRC[p['k']], p['a'] + t - p['out']
    raise ValueError(f'{t} not in part {part}')

def pose(name, mirror):
    out = W / f"pose_{name}{'_m' if mirror else ''}.png"
    if not out.exists():
        im = Image.open(W / POSE[name]).convert('RGBA'); (ImageOps.mirror(im) if mirror else im).save(out)
    return out

def cover(name):
    n, part, t, cx, lines, ps, mirror, chip = C[name]; art = W / f'cover_art_{name}.png'
    if not art.exists():
        src, s = src_at(part, t); subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', f'{s:.3f}', '-i', src, '-frames:v', '1', str(art)], check=True)
    w, h = Image.open(art).size; sw = round(h * 9 / 16); x0 = max(0, min(w - sw, round(cx * w - sw / 2)))
    size = min(150, int(1800 / max(len(s) for s, _ in lines)))   # Impact capitals ~0.55 em: keeps the longest line inside ~1000 px
    out = UP / 'Shorts' / f'Short {n} - {SLUG[name]} - cover.jpg'; out.parent.mkdir(exist_ok=True)
    b = {"size": [1080, 1920], "art": str(art), "art_box": [x0, 0, x0 + sw, h], "grade": [1.12, 1.35, 1.22],
         "cutout": {"path": str(pose(ps, mirror)), "height": 0.52, "bleed_right": 70, "fade_left": 0 if mirror else 0.1, "outline": 9, "glow": chip if chip != '#111522' else '#ff3df0'},
         "title": [{"y": 200, "size": size, "center": True, "parts": [[lines[0][0], lines[0][1]]]},
                   {"y": 200 + int(size * 1.18), "size": size, "center": True, "parts": [[lines[1][0], lines[1][1]]]}],
         "stamps": [{"text": "GTA 6 CHAPTER 3", "at": [270, 64], "size": 52, "color": chip, "angle": -3}],
         "out": str(out)}
    bp = W / f'brief_cover_{name}.json'; bp.write_text(json.dumps(b, indent=1), encoding='utf-8'); cutout.main(bp)

def long_p2():   # Part 2 thumbnails: the shocked art, so Part 1 and Part 2 do not share a character
    for v in 'AB':
        bp = W / f'brief_p2_thumb_{v}.json'; b = json.loads(bp.read_text())
        b['cutout']['path'] = 'me_shock.png'; b['cutout']['fade_left'] = 0.06; b['cutout']['height'] = 1.05
        bp.write_text(json.dumps(b)); cutout.main(bp)
        (UP / f'GTA6 Ch3 Part 2 - thumbnail {v}.jpg').write_bytes((W / f'p2_thumb_{v}.jpg').read_bytes())

if __name__ == '__main__':
    names = [a for a in sys.argv[1:] if a != 'long']
    if 'long' in sys.argv or not sys.argv[1:]: long_p2()
    for nm in names or (list(C) if not sys.argv[1:] else []): cover(nm)
