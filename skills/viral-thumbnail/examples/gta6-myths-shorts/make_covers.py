"""make_covers.py [ID ...] -> UPLOAD/Shorts/covers/cover-ID-slug.jpg (1080x1920) with viral-thumbnail's cutout.py:
a clean frame of the Short's hero moment from the long 4K video (cropped 9:16 around the action, clear of the facecam corner),
chunky question title on top, CONFIRMED + BUSTED stamps (the approved myth look), the user's AI character bottom right."""
import json, subprocess, sys, importlib.util
from pathlib import Path
SRC = r"%USERPROFILE%\Videos\pipeline\GTA6-Myths\UPLOAD\GTA6-Myths-final-4K.mp4"
W = Path(r"%USERPROFILE%\Videos\pipeline\GTA6-Myths\work-shorts"); CV = W / 'covers'; CV.mkdir(exist_ok=True)
OUT = Path(r"%USERPROFILE%\Videos\pipeline\GTA6-Myths\UPLOAD\Shorts\covers"); OUT.mkdir(exist_ok=True)
SK = Path.home() / '.claude/skills/viral-thumbnail'
spec = importlib.util.spec_from_file_location('cutout', SK / 'scripts/cutout.py'); cutout = importlib.util.module_from_spec(spec); spec.loader.exec_module(cutout)
V, WH = '#d6ff3a', '#ffffff'
# id: (slug, final time, crop centre x in the 4K frame, chip, [(line, colour), ...])
C = {
 '01': ('gas-station-explodes', 690.0, 1900, 'MYTH #10', [('GAS STATION', WH), ('EXPLODES?', V)]),
 '02': ('flip-car-by-hand', 316.6, 2100, 'MYTH #5', [('FLIP A CAR', WH), ('BY HAND?', V)]),
 '03': ('fly-through-windshield', 568.5, 2250, 'MYTH #8', [('FLY THROUGH THE', WH), ('WINDSHIELD?', V)]),
 '04': ('drink-and-drive', 1655.7, 1950, 'MYTH #20', [('DRINK', WH), ('AND DRIVE?', V)]),
 '05': ('atm-tow-truck', 2392.4, 1900, 'MYTH #28', [('RIP AN ATM WITH', WH), ('A TOW TRUCK?', V)]),
 '06': ('forklift', 2716.6, 1750, 'MYTH #33', [('WHAT CAN THE', WH), ('FORKLIFT LIFT?', V)]),
 '07': ('penthouse-jump', 2955.0, 2200, 'MYTH #37', [('PENTHOUSE', WH), ('JUMP?', V)]),
 '08': ('secret-fastest-car', 3154.5, 1650, 'SECRET MYTH', [('HIDDEN', WH), ('FASTEST CAR', V)]),
 '09': ('car-details', 157.0, 1750, '3 MYTHS TESTED', [('3 CAR', WH), ('MYTHS', V)]),
 '10': ('car-tricks', 428.6, 1950, '3 MYTHS TESTED', [('3 CAR', WH), ('TRICKS', V)]),
 '11': ('npc-and-taxi', 732.5, 1650, '3 MYTHS TESTED', [('TAXI', WH), ('MYTHS', V)]),
 '12': ('escape-the-cops', 1727.5, 1950, '3 MYTHS TESTED', [('ESCAPE', WH), ('THE COPS?', V)]),
 '13': ('cops', 1413.6, 1950, '4 MYTHS TESTED', [('4 COP', WH), ('MYTHS', V)]),
 '14': ('phone-and-camera', 1123.5, 1900, '3 MYTHS TESTED', [('PHONE', WH), ('MYTHS', V)]),
 '15': ('life-hacks', 2519.1, 1950, '2 MYTHS TESTED', [('LIFE', WH), ('HACKS?', V)]),
 '16': ('water', 2146.8, 2100, '4 MYTHS TESTED', [('4 WATER', WH), ('MYTHS', V)]),
 '17': ('crazy-vehicles', 2553.0, 1750, '3 MYTHS TESTED', [('CRAZY', WH), ('VEHICLES', V)]),
 '18': ('train-and-moon', 2800.5, 1400, '3 MYTHS TESTED', [('STOP THE', WH), ('TRAIN?', V)]),
 '19': ('arthur-morgan-hat', 1843.0, 2400, 'MYTH #23', [("ARTHUR'S HAT", WH), ('IN GTA 6?', V)]),
}

def brief(sid):
    slug, t, cx, chip, lines = C[sid]; art = CV / f"art_{sid}.png"
    if not art.exists():
        subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-ss", f"{t:.2f}", "-i", SRC, "-frames:v", "1", str(art)], check=True)
    x0 = max(660, min(3840 - 1216, cx - 608))  # 9:16 slice, never over the facecam box (x < 640)
    size = 150 if max(len(s) for s, _ in lines) <= 11 else 118
    return {"size": [1080, 1920], "art": str(art), "art_box": [x0, 0, x0 + 1216, 2160], "grade": [1.12, 1.35, 1.2],
            "cutout": {"path": str(SK / 'assets/me_gta_style.png'), "height": 0.5, "bleed_right": 70, "fade_left": 0.12, "outline": 9, "glow": "#ff3df0"},
            "title": [{"y": 210, "size": size, "center": True, "parts": [[lines[0][0], lines[0][1]]]},
                      {"y": 210 + int(size * 1.18), "size": size, "center": True, "parts": [[lines[1][0], lines[1][1]]]}],
            "stamps": [{"text": chip, "at": [300 if len(chip) < 10 else 230, 70], "size": 64, "color": "#111522", "angle": -3},
                       {"text": "CONFIRMED", "at": [40, 640], "size": 64, "color": "#12a538", "angle": -6},
                       {"text": "BUSTED", "at": [90, 790], "size": 64, "color": "#e8202a", "angle": 7}],
            "out": str(OUT / f"cover-{sid}-{slug}.jpg")}

if __name__ == '__main__':
    for sid in sys.argv[1:] or sorted(C):
        bp = CV / f"brief_{sid}.json"; bp.write_text(json.dumps(brief(sid), indent=1), encoding='utf-8'); cutout.main(bp)
