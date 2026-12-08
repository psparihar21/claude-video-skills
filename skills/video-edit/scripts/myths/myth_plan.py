"""Myth video keep-plan -> plan.json.
Each myth = list of source ranges (best take only, retakes and side chatter left out by hand from the transcript).
Inside a range: speech kept with padding; silent gaps > GAP s shrink to a short tail + head, plus the loudest game moments
(the myth's result usually has no talking) and a longer pre-roll before a verdict line."""
import json, re, numpy as np, soundfile as sf
SR = 48000
MYTHS = [  # (num, card name, verdict, [(a, b), ...])  verdict C confirmed, B busted, H half true
    (0, 'INTRO', None, [(21.0, 40.6)]),
    (1, 'Indicators Work', 'C', [(45.2, 55.4), (62.0, 128.0)]),
    (2, 'Secret Vehicle Menu', 'C', [(164.6, 237.5)]),
    (3, 'Side-Mirror Collision', 'C', [(253.9, 352.5)]),
    (4, 'Tight-Parking Squeeze', 'C', [(363.7, 505.0)]),
    (5, 'Flip Your Car by Hand', 'C', [(538.3, 566.0), (572.5, 580.0), (630.8, 640.0), (827.5, 882.15)]),   # r5: friend chat after "confirm hai" cut
    (6, 'Revving Blows the Engine', 'B', [(959.7, 1137.0)]),
    (7, 'Light Poles Break', 'C', [(1165.8, 1219.0)]),
    (8, 'Fly Through the Windshield', 'C', [(1257.1, 1286.0), (1305.0, 1316.0), (1345.4, 1366.8), (1375.6, 1383.9),   # r5: tighter, 1383.9-1438.7 cut
                                            (1438.7, 1445.0), (1461.5, 1471.0), (1525.5, 1546.0)]),
    (9, 'Tailgating Freaks Out NPCs', 'C', [(1895.7, 2105.0)]),           # r5: "agli bata..." at the end cut
    (10, 'Gas Station Explodes', 'C', [(2130.0, 2187.0)]),
    (11, 'Taxi Fast Travel', 'C', [(2268.4, 2369.65)]),
    (12, 'Unlimited "Hurry Up"', 'B', [(2369.65, 2449.6)]),               # r5: ends after "twelfth myth busted"
    (13, 'Escape Cops in a Taxi', 'H', [(2470.4, 2617.5)]),
    (14, 'Snapmatic Shows Locations', 'C', [(2682.7, 2726.0), (2751.2, 2768.7), (3889.6, 3901.0), (3927.0, 4037.45)]),  # r5: tries bridged
    (15, 'Photos Make People Angry', 'B', [(4113.7, 4430.0), (4433.7, 4438.3)]),
    (16, 'Photograph the Cops', 'C', [(4438.3, 4447.0), (5207.0, 5216.8), (5292.0, 5345.0)]),   # r5: running cut, photos kept
    (17, 'Cap + Shades Fool the Cops', 'C', [(5354.4, 5537.0)]),
    (18, 'Free Guns in Cop Cars', 'C', [(5544.5, 5642.3)]),
    (19, 'Siren Pulls Cars Over', 'C', [(5717.3, 5871.0)]),
    (20, 'Drink and Drive', 'C', [(5875.2, 6090.0), (6098.0, 6246.0)]),
    (21, 'Dive to Escape the Cops', 'B', [(6274.7, 6421.0)]),
    (22, 'Your Car Gets Impounded', 'C', [(6440.0, 6490.6)]),             # r5: sentence was cut
    (23, "Arthur Morgan's Hat", 'C', [(6710.7, 6746.0), (7141.0, 7152.0), (7226.0, 7291.0), (7380.5, 7391.0), (7466.0, 7481.0)]),
    (24, 'Eating Makes You Fat', 'C', [(7486.0, 8037.0)]),
    (25, 'Shot Boats Sink', 'C', [(8037.6, 8467.0)]),                     # r5: starts on "myth number 25"
    (26, 'Jason Raises His Gun in Water', 'C', [(8481.0, 8541.5)]),
    (27, 'Cars Drive Underwater', 'B', [(8541.8, 8685.0)]),
    (270, 'BONUS: Alligators in the Rivers', 'C', [(8728.5, 8752.0)]),
    (28, 'Rip an ATM with a Tow Truck', 'C', [(8770.3, 9016.0)]),
    (29, 'Shove a Shopping Cart', 'C', [(9089.9, 9192.0)]),
    (30, 'Medkits in Ambulances', 'C', [(10239.6, 10279.0)]),             # r5: starts at "myth number 30 thi ki..."
    (31, 'Fire Truck Water Cannon', 'C', [(10756.6, 10856.0)]),
    (32, 'Watches Show Real Time', 'C', [(10943.2, 11021.0)]),
    (33, 'The Forklift', 'C', [(12473.3, 12881.0)]),
    (34, 'Stop a Train with Your Car', 'C', [(12950.7, 12991.35)]),
    (35, 'Drive the Train', 'B', [(12991.35, 13152.6)]),
    (36, 'Start a Forest Fire', 'H', [(13858.85, 13935.0)]),
    (37, 'Adrenaline Survives a Penthouse Jump', 'B', [(14201.0, 14262.0)]),
    (38, 'Shoot the Moon', 'B', [(14307.7, 14492.0)]),
    (99, 'SECRET MYTH', None, [(16149.0, 16359.0)]),
    (100, 'OUTRO', None, [(16388.5, 16432.0)]),
]
JUNK = set('हुआ है कर दो करते हैं हुए सब्सक्राइब प्रस्तुति प्रस्तुत्र झाल अजय को करने के लिए कि प्रेम'.split())
GAP, TAIL, HEAD, PAD0, PAD1 = 2.0, 0.7, 0.6, 0.25, 0.4
# spoken retakes / stutters (source s): cut from the first take to the start of the last one (user 2026-12-01: "use the last one").
# Found by scripts/retakes.py, checked by hand; edges placed on real pauses in the mic energy (transcript/cut_profiles.txt),
# because Whisper word times were up to 0.5 s off. Myth 4 "apna banda ... apne bande" left in: no clean pause to cut on.
RETAKES = [(53.35, 55.4),        # 1  dangling "myth first mein" before a restart
           (164.6, 169.31),      # 2  "second myth" x3 -> last
           (253.9, 259.95),      # 3  "teesri myth hai ki..." -> "myth third yeh hai ki"
           (546.47, 547.8),      # 5  "pichhle GTA 6 ki" -> "pichhle GTA games ki"
           (1165.8, 1166.9),     # 7  "myth 7 hai" -> "myth 7"
           (1199.7, 1200.8),     # 7  "light post light post"
           (1213.13, 1214.42),   # 7  "to yeh myth bhi hai" -> "to yeh myth bhi confirmed hai"
           (6710.7, 6714.4),     # 23 "myth number 23 to sab" -> "myth number 23"
           (6720.56, 6721.28),   # 23 "red dead red dead"
           (7728.85, 7731.86),   # 24 myth restated after the eating montage
           (8049.01, 8050.22),   # 25 "boat ko boat ke andar"
           (8770.3, 8775.3),     # 28 "tow truck utha liya" x3 -> last
           (10841.1, 10843.45),  # 31 "myth number 31 31" -> "myth number 31 bhi confirmed"
           (10998.9, 11000.01),  # 32 "myth number 32 myth number 32"
           (12498.48, 12500.43), # 33 "ID ke neeche IND ke neeche"
           (14482.96, 14484.92)] # 38 "koi hi easter aage koi bhi" -> "koi bhi easter egg nahi aata"
RETAKES += [(6149.7, 6152.3)]   # 20 "cut cut cut" (said to the editor)
RETAKES += [(14222.8, 14226.2)]  # 37 pitch-dark stairwell (found by blackdetect on the r5 preview)
# r5 (user 2026-12-02): action the silence-squeeze dropped, kept whole (src s, picked by eye on sheets/r5/*.jpg)
EXTRA = {4: [(476.0, 485.2)],                                   # parks between cars, gets in with no squeeze animation
         5: [(869.5, 874.5)],                                   # Jason flips the car
         6: [(984.1, 988.4), (1100.0, 1113.0)],                 # both tire bursts
         8: [(1305.0, 1316.0), (1464.0, 1470.0), (1526.0, 1532.5)],   # crash, drift, crash through the windshield
         10: [(2163.0, 2175.4)],                                # car into the gas station
         13: [(2484.0, 2496.0), (2518.0, 2537.6), (2556.5, 2580.4)],  # fight, phone + map, taxi with cops + "can't skip" notice
         14: [(4009.9, 4026.5)],                                # ramp + jump
         16: [(5292.0, 5328.5)],                                # photos of the cops -> they shoot
         18: [(5562.0, 5572.0)],                                # guns + armour from the trunk
         20: [(6029.0, 6037.0), (6131.0, 6143.0), (6149.0, 6156.0), (6170.0, 6174.0), (6179.0, 6191.0), (6200.0, 6207.0), (6214.0, 6232.0)],
         21: [(6369.6, 6381.0)],                                # the dive
         23: [(7142.0, 7150.0), (7383.0, 7390.5)],              # map; "reel chala rahi hai" joke
         24: [(7540.5, 7547.0), (7700.0, 7712.0), (7726.0, 7731.0), (7736.0, 7748.0), (7762.0, 7768.0), (7938.0, 7946.0), (7955.0, 7962.0)],
         27: [(8565.3, 8592.0), (8609.0, 8622.2), (8650.0, 8668.2)],  # steal, flip, flip back by hand, into the water
         270: [(8728.5, 8737.1)],                               # the river + alligator lunge at 8734.5
         35: [(13050.1, 13062.0), (13082.5, 13092.0)],          # searching the train for a cab
         37: [(14212.8, 14262.0)],                              # roof, jump, fall, wasted
         38: [(14363.5, 14372.5), (14385.0, 14392.0), (14426.5, 14436.0)],  # shooting the moon, cops arrive
         99: [(16290.0, 16358.0)]}                              # map + more of the red car
VERDICT = re.compile(r'कंफ|कन्फ|कंफॉ|confirm|Confirm|बस्ट|busted|Busted|वस्टेड')

seg = json.load(open('transcript/segments.json', encoding='utf-8'))
def junk(s):
    w = re.sub(r'[^\w\s]', ' ', s['text']).split()
    return (len(w) <= 4 and all(x in JUNK for x in w)) or (s['lp'] < -1.0 and len(w) <= 3)
speech = [s for s in seg if not junk(s)]
import os
VAD = json.load(open('transcript/vad.json'))['regions']
BLACK = json.load(open('black_src.json')) if os.path.exists('black_src.json') else []

# game loudness, 0.1 s RMS dB (streamed)
g_db = []
with sf.SoundFile('audio/game.wav') as f:
    while True:
        x = f.read(SR * 60, dtype='float32')
        if not len(x): break
        x = x.mean(1); n = len(x) // 4800
        g_db.append(20 * np.log10(np.sqrt((x[:n * 4800].reshape(n, 4800) ** 2).mean(1)) + 1e-9))
g_db = np.concatenate(g_db)
def gdb(a, b): return g_db[int(a * 10):int(b * 10)]

def keep_range(a, b):
    sp = [[max(a, s['start'] - PAD0), min(b, s['end'] + PAD1), bool(VERDICT.search(s['text']))] for s in speech if s['end'] > a and s['start'] < b]
    out = []
    marks = [[a, a, False]] + sp + [[b, b, False]]
    for (s0, e0, _), (s1, e1, v1) in zip(marks, marks[1:]):
        if s0 < e0: out.append([s0, e0])
        gap = s1 - e0
        if gap <= GAP: out.append([e0, s1]); continue
        if e0 > a: out.append([e0, e0 + TAIL])   # no stray tail at the range start
        pre = 5.0 if v1 else HEAD
        # loudest game moments inside the gap: one 3.5 s window per 25 s of gap, max 3, only if clearly above the gap's median
        d = gdb(e0 + TAIL, s1 - pre)
        if len(d) > 40:
            med = np.median(d); k = min(2, int(gap // 30) + 1); taken = []
            sm = np.convolve(d, np.ones(10) / 10, 'same')
            for _ in range(k):
                i = int(np.argmax(sm));
                if sm[i] < med + 8: break
                t = e0 + TAIL + i / 10; taken.append([max(e0 + TAIL, t - 2.2), min(s1 - pre, t + 1.3)])
                sm[max(0, i - 60):i + 60] = -200
            out += taken
        if s1 < b: out.append([max(e0, s1 - pre), s1])   # no stray lead-in at the range end
    return out

def cut(out, c0, c1):
    nxt = []
    for x, y in out:
        if y <= c0 or x >= c1: nxt.append([x, y])
        else:
            if x < c0: nxt.append([x, c0])
            if y > c1: nxt.append([c1, y])
    return nxt

def finish(out):
    """after the squeeze + EXTRA union: drop black screens (except talk over them) and spoken retakes, then merge"""
    # drop black respawn / loading screens (found in the preview, black_src.json) except where he is talking over them
    for x0, x1 in BLACK:
        talk = [[max(x0, s0 - 0.2), min(x1, e0 + 0.2)] for s0, e0 in VAD if e0 > x0 and s0 < x1]   # voice energy, tighter than Whisper spans
        cs, t = [], x0
        for s0, e0 in sorted(talk):
            if s0 > t: cs.append([t, s0])
            t = max(t, e0)
        if t < x1: cs.append([t, x1])
        for c0, c1 in cs:
            if c1 - c0 >= 0.4: out = cut(out, c0, c1)
    for c0, c1 in RETAKES: out = cut(out, c0, c1)
    out.sort(); m = []
    for x, y in out:
        if y - x < 0.05: continue
        if m and x <= m[-1][1] + 0.25: m[-1][1] = max(m[-1][1], y)
        else: m.append([x, y])
    return m

plan, t = [], 0.0
for num, name, ver, rngs in MYTHS:
    ks = finish([k for a, b in rngs for k in keep_range(a, b)] + [list(r) for r in EXTRA.get(num, [])])
    dur = sum(y - x for x, y in ks)
    plan.append({'num': num, 'name': name, 'verdict': ver, 'keep': [[round(x, 3), round(y, 3)] for x, y in ks], 'dur': round(dur, 2), 'out_start': round(t, 2)})
    t += dur
json.dump(plan, open('plan_myths.json', 'w'), indent=1)
for p in plan: print(f"{p['num']:>3} {p['name'][:34]:34} {p['verdict'] or '-'} {p['dur']/60:5.2f} min  {len(p['keep'])} cuts  at {p['out_start']/60:5.2f}")
print(f'TOTAL {t/60:.1f} min, {sum(len(p["keep"]) for p in plan)} kept ranges')

