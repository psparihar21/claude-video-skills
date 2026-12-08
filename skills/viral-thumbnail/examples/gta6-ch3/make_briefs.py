"""4 cutout briefs with the Vice City art (me_vc_cut.png): A = new Vice City frame, B = the earlier crash frame + WASTED!."""
import json
base = {"cutout": {"path": "me_vc_cut.png", "height": 1.08, "y": -20, "bleed_right": 60, "fade_left": 0.04, "outline": 9, "glow": "#ff3df0"},
        "title": [{"y": 18, "size": 120, "x": 34, "parts": [["GTA 6", "#ffffff"]]},
                  {"y": 146, "size": 150, "x": 30, "parts": [["CHAPTER 3", "#d6ff3a"]]}],
        "grade": [1.15, 1.4, 1.18]}
P = lambda n: {"text": f"PART {n}", "at": [40, 455], "size": 78, "color": "#7b2cff", "angle": -6}
W = {"text": "WASTED!", "at": [50, 585], "size": 62, "color": "#e8202a", "angle": 5}
for art, box, stamps, out in [('f_2_2044.png', [520, 120, 2560, 1268], [P(1)], 'p1_thumb_A.jpg'),
                              ('f_2_1863.5.png', [500, 0, 2560, 1159], [P(1), W], 'p1_thumb_B.jpg'),
                              ('f_4_984.png', [0, 0, 2048, 1152], [P(2)], 'p2_thumb_A.jpg'),
                              ('f_3_5678.6.png', [1150, 250, 2560, 1043], [P(2), W], 'p2_thumb_B.jpg')]:
    json.dump(dict(base, art=art, art_box=box, stamps=stamps, out=out), open(f'brief_{out[:-4]}.json', 'w'))
