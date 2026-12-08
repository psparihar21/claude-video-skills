"""short.py NAME SRC OUT [--test] : a 9:16 Short clipped from the FINISHED long video (same picture, original sound; channel standard 5).
Segments (start, end, crop centre as a fraction of the width, or None = whole frame over a blurred fill for cutscenes / two-shots)
are on the long video's timeline, cut only between dialogue lines (subruns.py); hard cuts with 30 ms audio fades,
hook line on top for the first 3 s (auto-fitted to the width), optional zoomed HUD inset (race position) cut from the same frames.
--test: 540x960 x264 from the 720p preview, to check layout and cuts before the 4K finals exist.
Then: brand_wrap.ps1 -Mode short, then short_loud.py (-14 LUFS, TP <= -1.5). Keep the payoff out of the last 3.6 s (end card)."""
import sys, subprocess
from PIL import Image, ImageDraw, ImageFont
WH, V = '#ffffff', '#d6ff3a'
SHORTS = {   # part, segments, hook; times = final timeline of that part (Part 2 after the 2026-12-08 map cut)
    # Part 1 street race: 3rd -> crash to last -> up to 1st -> crash to 5th -> wins on the line
    # 4th value = second of the segment where the game's position counter disappears (finish line): the inset stops there
    'race': (1, [(3924.0, 3931.0, .5), (3943.0, 3949.0, .5), (4007.0, 4033.0, .5), (4044.5, 4063.0, .5, 9.3)],
             [('LAST PLACE', WH), ('TO 1ST?', V)], (.898, .831, .973, .883)),
    # Part 1 highway: scrapes a truck, then flies off the highway and lands upside down on a rooftop, Lucia crawls out
    'roof': (1, [(3718.0, 3736.0, .5), (3746.0, 3779.0, .55)], [('OFF THE HIGHWAY', WH), ('ONTO A ROOF?!', V)], None),
    # Part 1 pawn shop: hold-up, safe code, smashes the cases, the back office fight
    'pawn': (1, [(6828.0, 6840.0, .45), (6850.0, 6858.0, .45), (6870.5, 6884.0, .5), (6897.0, 6920.0, .5)], [('PAWN SHOP', WH), ('HOLD-UP', V)], None),
    # Part 1 mom's open house: a gang member puts a gun to Lucia's head; Lucia comes back in an excavator
    'excavator': (1, [(3124.6, 3136.8, None), (3233.6, 3241.8, .5), (3284.2, 3314.4, .5)], [('GUN TO HER HEAD...', WH), ('SO SHE GOT THIS', V)], None),
    # Part 1 jewelry store hit: in with Jason, smash the cases, crack the safe, out into the sunset
    'jewelry': (1, [(7454.5, 7464.0, .5), (7477.0, 7492.0, .5), (7574.0, 7590.0, .5), (7597.7, 7610.0, .5)], [('JEWELRY STORE', WH), ('HIT!', V)], None),
    # Part 1 Jason: phone call, crash, carjacks a jeep, crashes again -> WASTED
    'wasted': (1, [(5440.7, 5460.5, .5), (5464.0, 5476.0, .5), (5488.0, 5513.0, .5)], [('HE SURVIVED', WH), ('THE FIRST CRASH...', V)], None),
    # Part 2 steal the car for Raul: chop-shop shootout -> takes the car -> cops, a flip, two wheels, engine damaged -> crash, takes another car
    'raul': (2, [(5231.967, 5243.967, .42), (5269.467, 5277.967, .5), (5315.967, 5329.967, .5), (5405.967, 5421.967, .5), (5447.967, 5458.967, .5)],
             [('WORST CAR THEFT', WH), ('EVER?', V)], None),
    # Part 2 drug lab: first try the lab catches fire -> WASTED; second try: shoots it up, it explodes, walks out
    'lab': (2, [(3764.0, 3787.4, .5), (3975.6, 3980.0, .5), (3982.4, 4005.0, .45)], [('TRY #1: WASTED', WH), ('TRY #2?', V)], None),
    # Part 2 night break-in: the Amethyst necklace from the safe, then the getaway crash ("I told you I should drive!")
    'necklace': (2, [(192.0, 214.9, .45), (461.0, 492.0, .5)], [('I TOLD YOU', WH), ('I SHOULD DRIVE!', V)], None),
    # Part 2 port job: the crane takes the container with the car; she chases the truck on a bike, jumps in, drives the supercar out
    'port': (2, [(2644.9, 2661.3, .5), (2768.5, 2812.0, .5)], [('SUPERCAR IN A TRUCK?', WH), ('SHE JUMPED IN', V)], None),
    # Part 2 after dinner: Lucia in a red dress rolls the jeep at sunset
    'jeep': (2, [(2265.0, 2316.0, .5)], [('ONE WRONG TURN...', WH), ('JEEP FLIPPED!', V)], None),
    # Part 2 Donovan Banks hit: safe, cases, out the door, swaps cars in a parking garage
    'donovan': (2, [(617.0, 629.0, .5), (639.0, 650.6, .5), (664.0, 677.6, .5), (735.6, 757.3, .5)], [('ROB IT ALL...', WH), ('THEN SWAP CARS', V)], None),
}
if __name__ == '__main__':
    name, src, out = sys.argv[1], sys.argv[2], sys.argv[3]; test = '--test' in sys.argv; _, SEGS, HOOK, HUD = SHORTS[name]
    OW, OH = (540, 960) if test else (2160, 3840); k = OW / 2160
    W, H = [int(x) for x in subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v', '-show_entries', 'stream=width,height', '-of', 'csv=p=0', src], capture_output=True, text=True).stdout.strip().split(',')]

    hook = out.rsplit('.', 1)[0] + '_hook.png'   # Impact, white + volt, black stroke, coral extrude (channel look), shrunk to fit 2000 px
    im = Image.new('RGBA', (OW, int(680 * k))); d = ImageDraw.Draw(im)
    size = min(250, *[int(250 * 2000 / d.textlength(t, font=ImageFont.truetype('impact.ttf', 250))) for t, _ in HOOK])
    f = ImageFont.truetype('impact.ttf', int(size * k))
    for i, (t, c) in enumerate(HOOK):
        x = (OW - d.textlength(t, font=f)) / 2; y = int((40 + i * size * 1.2) * k); sw = max(2, int(16 * k))
        for e in range(int(12 * k), 0, -1): d.text((x + e, y + e), t, font=f, fill='#ff5a4e', stroke_width=sw, stroke_fill='#ff5a4e')
        d.text((x, y), t, font=f, fill=c, stroke_width=sw, stroke_fill='black')
    im.save(hook)

    cw = round(H * 9 / 16 / 2) * 2; ins, g, cat = [], [], ''
    for i, (a, b, cx, *hud_end) in enumerate(SEGS):
        nf = round((b - a) * 30); dur = nf / 30   # exact frame count per segment: no A/V drift at joins
        ins += ['-ss', f'{a:.3f}', '-t', f'{dur + 0.2:.3f}', '-i', src]
        tail = f'setsar=1,fps=30,trim=end_frame={nf},setpts=PTS-STARTPTS'
        if cx is None:   # cutscene / two-shot: the whole 16:9 frame over a blurred, darkened fill
            g.append(f'[{i}:v]split[fa{i}][fb{i}]')
            g.append(f'[fa{i}]scale={OW}:{OH}:force_original_aspect_ratio=increase,crop={OW}:{OH},boxblur=40:2,eq=brightness=-0.12[bg{i}]')
            g.append(f'[fb{i}]scale={OW}:-2:flags=lanczos[fg{i}]')
            g.append(f'[bg{i}][fg{i}]overlay=(W-w)/2:(H-h)/2,{tail}[v{i}]')
        else:
            x = max(0, min(W - cw, round(cx * W - cw / 2)))
            v = f'crop={cw}:{H}:{x}:0,scale={OW}:{OH}:flags=lanczos,{tail}'
            if HUD:
                x0, y0, x1, y1 = HUD; hw, hh = round((x1 - x0) * W), round((y1 - y0) * H); sw_ = round(OW * 0.3)
                en = f":enable='lt(t,{hud_end[0]})'" if hud_end else ''
                g.append(f'[{i}:v]split[m{i}][h{i}]'); g.append(f'[m{i}]{v}[b{i}]')
                g.append(f'[h{i}]crop={hw}:{hh}:{round(x0 * W)}:{round(y0 * H)},scale={sw_}:-2:flags=lanczos[hs{i}]')
                g.append(f'[b{i}][hs{i}]overlay=(W-w)/2:{round(1600 * k)}:shortest=1{en}[v{i}]')
            else: g.append(f'[{i}:v]{v}[v{i}]')
        g.append(f'[{i}:a]aresample=48000,atrim=end={dur:.6f},asetpts=PTS-STARTPTS,afade=t=in:d=0.03,afade=t=out:st={dur - 0.03:.6f}:d=0.03[a{i}]')
        cat += f'[v{i}][a{i}]'
    n = len(SEGS); ins += ['-loop', '1', '-t', '3', '-i', hook]
    g.append(f'{cat}concat=n={n}:v=1:a=1[cv][ca]')
    g.append(f"[cv][{n}:v]overlay=0:{round(150 * k)}:enable='lt(t,3)':eof_action=pass,format=yuv420p[v]")
    enc = (['-c:v', 'libx264', '-preset', 'veryfast', '-crf', '23'] if test else
           ['-c:v', 'hevc_nvenc', '-preset', 'p6', '-tune', 'hq', '-rc', 'vbr', '-cq', '18', '-b:v', '0', '-maxrate', '60M', '-bufsize', '120M', '-profile:v', 'main', '-tag:v', 'hvc1'])
    r = subprocess.run(['ffmpeg', '-hide_banner', '-v', 'error', '-y'] + ins + ['-filter_complex', ';'.join(g), '-map', '[v]', '-map', '[ca]'] + enc +
                       ['-r', '30', '-c:a', 'aac', '-b:a', '320k', '-ar', '48000', '-movflags', '+faststart', out], capture_output=True, text=True, encoding='utf-8', errors='replace')
    if r.returncode: print(r.stderr[-1500:]); sys.exit(1)
    want = sum(round((s[1] - s[0]) * 30) for s in SEGS) / 30
    got = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', out], capture_output=True, text=True).stdout)
    st = subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'stream=duration', '-of', 'csv=p=0', out], capture_output=True, text=True).stdout.split()
    print(out, f'{got:.2f}s (segments {want:.2f}s) streams', st); assert abs(got - want) < 0.1 and abs(float(st[0]) - float(st[1])) < 0.05
