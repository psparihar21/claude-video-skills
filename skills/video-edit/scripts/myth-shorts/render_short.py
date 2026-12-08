"""render_short.py ID [ID ...] -> out/short-ID-slug-raw.mp4 (2160x3840 HEVC, before brand_wrap).
Layout v2 (user 2026-12-02: "potrate format ... cut my face cam and add it on the top"): the facecam box of the long video
(x 4-638, y 956-1338 of the 3840x2160 frame) scaled to a 2160x1300 band on top, a thin volt line, the game cropped to fill
2160x2540 below (x 1001-2838, clear of the facecam and minimap). Question title over the bottom of the face band, verdict badge
over the spot where the long video's stamp sits (covers the half-cropped stamp), progress pills low in the game area. Hard cuts inside a myth with a 1.08 -> 1.0 punch-in, 0.3 s smoothleft between myths,
music bed (CC BY Kevin MacLeod) ducked under the voice, last 3.65 s left for the brand end card."""
import json, subprocess, sys; sys.path.insert(0, __import__("os").path.dirname(__file__))
from pathlib import Path
from plan import M, MUSIC, SHORTS, PINS, END_CUT, CLEAN_SKIP
import gfx
SRC = r"%USERPROFILE%\Videos\pipeline\GTA6-Myths\UPLOAD\GTA6-Myths-final-4K.mp4"
W = Path(r"%USERPROFILE%\Videos\pipeline\GTA6-Myths\work-shorts"); PC = W / 'pieces_v3'; OUT = W / 'out'; G = W / 'gfx'
XF, TAIL = 0.3, 3.65
CAM, CAMH, GAMEX, GAMEW = (634, 382, 4, 956), 1300, 1001, 1837  # crop boxes in the 4K long video; face: head top ~y 1030, chin ~1210 -> head below the Shorts top bar, chin above the title
MUSIC_LUFS = {'Hyperfun.mp3': -19.1, 'Funkorama.mp3': -16.1}; BED = -24.0
STAMPS = json.load(open(W / 'stamps.json'))
CARDS = json.load(open(W / 'cards.json')) if (W / 'cards.json').exists() else {}  # cards.py: the long video's own title card, my title waits for it
OBS = "%USERPROFILE%/Videos/PS5 Recordings/PS5 2026-11-30 22-52-21.mp4"  # the original recording (2560x1440): clean frames under the burned card
ALIGN = json.load(open(W / 'align.json')) if (W / 'align.json').exists() else {}  # key: [final time, OBS time] of the myth's first piece (align.py)
SA = json.load(open(W / 'stamp_align.json')) if (W / 'stamp_align.json').exists() else {}  # verdict: clean picture (align_stamps.py)
PILL_Y = 1980  # progress dots right under the question title (2026-12-04: the low spot is the verdict badge's now)
INTRO, CARD_LEN, CARD_Y, CARD_S = 2.6, 3.4, 1400, 0.78  # order (user 2026-12-03): brand intro, then a smaller myth card, then the question title
BLUE = [(x - 0.3, y + 0.3) for x, y in json.load(open(W / 'blue.json')) if not 2650 < x < 2670]  # 2656/2666 are a blue map, not a transition

def clean(rs):
    """Never open or close a piece on the long video's cobalt brand transition: trim the start to the clean side."""
    out = []
    for a, b in rs:
        for x, y in BLUE:
            if x < b and y > a:
                if x <= a + 1.5: a = max(a, y)
                elif y >= b - 1.5: pass  # a transition at the end stays: it carries the end of his sentence and is the channel's own wipe
                else: raise ValueError(f'transition {x:.2f}-{y:.2f} inside piece {a}-{b}')
        if b - a >= 0.6: out.append((round(a, 2), round(b, 2)))
    return out
for d in (PC, OUT, G): d.mkdir(exist_ok=True)

def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True, encoding='utf-8', errors='replace')
    if r.returncode: raise RuntimeError(' '.join(map(str, cmd))[:300] + '\n' + r.stderr[-1500:])
    return r.stdout

def piece(a, b, punch):
    p = PC / f"{a:.2f}_{b:.2f}_{int(punch)}.mkv"
    if not p.exists():
        d = b - a
        gh = 3840 - CAMH
        z = f"scale=w='2160*(1+0.08*max(0\\,1-t/0.2))':h=-2:eval=frame,crop=2160:{gh}," if punch else ''
        cw, ch, cx, cy = CAM
        fc = (f"[0:v]hwdownload,format=nv12,format=yuv420p,split=2[f][g];"
              f"[f]crop={cw}:{ch}:{cx}:{cy},scale=2160:{CAMH}:flags=lanczos,unsharp=5:5:0.7,setsar=1[cam];"
              f"[g]crop={GAMEW}:2160:{GAMEX}:0,scale=2160:{gh}:flags=lanczos,{z}setsar=1[game];"
              f"[cam][game]vstack=inputs=2,drawbox=x=0:y={CAMH - 6}:w=2160:h=12:color=0xD6FF3A:t=fill,format=yuv420p,fps=30[v];"
              f"[0:a]aresample=48000,afade=t=in:d=0.04,afade=t=out:st={d - 0.015:.3f}:d=0.015[a]")
        run(["ffmpeg", "-nostdin", "-y", "-loglevel", "error", "-hwaccel", "cuda", "-hwaccel_output_format", "cuda", "-ss", f"{a:.3f}", "-t", f"{d:.3f}",
             "-i", SRC, "-filter_complex", fc, "-map", "[v]", "-map", "[a]", "-c:v", "hevc_nvenc", "-preset", "p5", "-cq", "17", "-c:a", "pcm_s16le", str(p.with_suffix('.tmp.mkv'))])
        p.with_suffix('.tmp.mkv').rename(p)
    n = int(run(["ffprobe", "-v", "error", "-count_packets", "-select_streams", "v:0", "-show_entries", "stream=nb_read_packets", "-of", "csv=p=0", str(p)]))
    return p, n / 30

def piece_obs(a, b, s, aend=None):
    """Same layout as piece(), but the picture comes from the original recording at OBS time s (no burned-in myth card or verdict stamp);
    sound stays the final's. aend < b: the final's sound stops at aend (short fade) and the clean picture runs on to b in silence."""
    ae = b if aend is None else aend
    p = PC / (f"obs_{a:.2f}_{b:.2f}_{s:.2f}" + (f"_a{ae:.2f}" if aend is not None else '') + ".mkv")
    if not p.exists():
        d = b - a; da = ae - a; gh = 3840 - CAMH; cw, ch, cx, cy = CAM
        fo = 0.12 if aend is not None else 0.015
        fc = (f"[0:v]scale=3840:2160:flags=lanczos,format=yuv420p,split=2[f][g];"
              f"[f]crop={cw}:{ch}:{cx}:{cy},scale=2160:{CAMH}:flags=lanczos,unsharp=5:5:0.7,setsar=1[cam];"
              f"[g]crop={GAMEW}:2160:{GAMEX}:0,scale=2160:{gh}:flags=lanczos,setsar=1[game];"
              f"[cam][game]vstack=inputs=2,drawbox=x=0:y={CAMH - 6}:w=2160:h=12:color=0xD6FF3A:t=fill,format=yuv420p,fps=30[v];"
              f"[1:a]aresample=48000,atrim=0:{da:.3f},afade=t=in:d=0.04,afade=t=out:st={da - fo:.3f}:d={fo},apad=whole_dur={d:.3f}[a]")
        run(["ffmpeg", "-nostdin", "-y", "-loglevel", "error", "-ss", f"{s:.3f}", "-t", f"{d:.3f}", "-i", OBS, "-ss", f"{a:.3f}", "-t", f"{d:.3f}", "-i", SRC,
             "-filter_complex", fc, "-map", "[v]", "-map", "[a]", "-c:v", "hevc_nvenc", "-preset", "p5", "-cq", "17", "-c:a", "pcm_s16le", str(p.with_suffix('.tmp.mkv'))])
        p.with_suffix('.tmp.mkv').rename(p)
    n = int(run(["ffprobe", "-v", "error", "-count_packets", "-select_streams", "v:0", "-show_entries", "stream=nb_read_packets", "-of", "csv=p=0", str(p)]))
    return p, n / 30

def card_box(k):
    """Crop box of gfx/card_K.mov (union of the alpha over the animation, + margin), cached in gfx/card_boxes.json."""
    from PIL import Image
    bf = G / 'card_boxes.json'; boxes = json.load(open(bf)) if bf.exists() else {}
    if k not in boxes:
        bb = [9999, 9999, 0, 0]
        for t in (0.4, 0.8, 1.5, 2.5, 2.9):
            run(["ffmpeg", "-nostdin", "-y", "-v", "error", "-ss", str(t), "-i", str(G / f"card_{k}.mov"), "-frames:v", "1", "-vf", "format=rgba", str(G / 'box.png')])
            b = Image.open(G / 'box.png').split()[3].getbbox()
            if b: bb = [min(bb[0], b[0]), min(bb[1], b[1]), max(bb[2], b[2]), max(bb[3], b[3])]
        x0, y0, x1, y1 = max(0, bb[0] - 30), max(0, bb[1] - 30), min(3840, bb[2] + 30), min(2160, bb[3] + 30)
        x0, y0 = x0 - x0 % 2, y0 - y0 % 2
        boxes[k] = [x0, y0, (x1 - x0) // 2 * 2, (y1 - y0) // 2 * 2]; json.dump(boxes, open(bf, 'w'))
    return boxes[k]

def render(sid):
    _, slug, keys, mus, head = next(s for s in SHORTS if s[0] == sid)
    myths = []
    for mi, k in enumerate(keys):
        num, ttl, v, rs = M[k]; rs = clean(rs); last = mi == len(keys) - 1
        if last: rs[-1] = (rs[-1][0], round(rs[-1][1] - END_CUT, 2))  # the long video's next myth starts in that last second
        sp = [[a, b, j > 0, None] for j, (a, b) in enumerate(rs)]  # spec: from, to, punch-in, OBS offset (None = the final's picture)
        c = CARDS.get(k, 0)
        if c:  # the first c s carry the long video's big card: take that picture from the original recording instead
            assert k in ALIGN, f'{k}: burned card but no align.json entry (run align_all.py)'
            fa, oa = ALIGN[k]; a, b = rs[0]; cut = round(min(b, a + c + 0.5), 2)
            # the rest of the first range continues the same shot: no punch-in on it
            sp = [[a, cut, False, oa - fa]] + ([[cut, b, False, None]] if b - cut >= 0.2 else []) + sp[1:]
        hits = [e['a'] for e in STAMPS if any(a <= e['a'] < b for a, b in rs) and e.get('myth', k) == k]
        sa = hits[0] if hits else None
        clean_v = sa is not None and k in SA and k not in CLEAN_SKIP
        if clean_v:  # the long video's own stamp slams in ~0.5 s before it is detected: clean picture from there on
            j = next(i for i, s in enumerate(sp) if s[0] <= sa < s[1]); a, b, pu, o = sp[j]
            assert o is None, f'{k}: verdict inside the card piece'
            x0 = round(max(a, sa - 0.7), 2) if sa - 0.7 - a >= 0.3 else a
            bounds = [x0] + [f for f, _ in SA[k][1:] if x0 + 0.1 < f < b - 0.1] + [b]
            offs = [next(o for f, o in reversed(SA[k]) if f <= max(x + 0.1, SA[k][0][0])) for x in bounds[:-1]]  # a cut < 0.1 s in counts
            sp = sp[:j] + ([[a, x0, pu, None]] if x0 > a else []) + \
                 [[x, y, pu if (i == 0 and x0 == a) else False, o] for i, (x, y, o) in enumerate(zip(bounds, bounds[1:], offs))] + sp[j + 1:]
        elif sa is not None: print(f'{k}: long video picture at the verdict (skip list or no stamp_align.json entry): badge covers its stamp')
        # where the verdict lands, measured on the nominal lengths (the real ones differ by < 1 frame per piece)
        st = None if sa is None else sum(y - x for x, y, _, _ in sp if y <= sa) + sa - next(x for x, y, _, _ in sp if x <= sa < y)
        ext = 0.0
        if last:  # after the last word: hold the verdict for >= 1.8 s, then TAIL under the brand end card
            hold = 0.0 if st is None else max(0.0, 1.8 - (sum(y - x for x, y, _, _ in sp) - (st - 0.35)))
            ext = round(hold + TAIL, 2)
        parts = []
        for i, (a, b, pu, o) in enumerate(sp):
            if o is None: parts.append(piece(a, b, pu))
            elif last and i == len(sp) - 1 and ext: parts.append(piece_obs(a, b + ext, a + o, aend=b))  # clean picture runs on
            else: parts.append(piece_obs(a, b, a + o))
        freeze = ext if (last and sp[-1][3] is None) else 0.0  # no clean picture to run on: hold the last frame
        acc = sum(dd for _, dd in parts) + freeze
        assert v is None or st is not None, f'{k}: no verdict stamp inside its ranges'
        def f2s(t, sp=sp, parts=parts):  # final-video time -> time inside this myth
            o = 0.0
            for (a, b, _, _), (_, dd) in zip(sp, parts):
                if t < b: return o + max(0.0, t - a)
                o += dd
            return o
        pins = [(f2s(x), f2s(y), txt) for x, y, txt in PINS.get(k, [])]
        myths.append(dict(k=k, parts=parts, dur=acc, st=st, v=v, num=num, ttl=ttl, freeze=freeze, pins=pins, clean=clean_v))
    T = [sum(m['dur'] for m in myths[:i]) - i * XF for i in range(len(myths))]
    total = T[-1] + myths[-1]['dur']; end_ov = total - TAIL
    sw = [0.0] + [T[i] + XF / 2 for i in range(1, len(myths))] + [end_ov]  # overlay switch times

    inputs, fc, ov, nin = [], [], [], [0]  # ov: (png, y, t0, t1)
    ct = [INTRO if i == 0 else T[i] + 0.15 for i in range(len(myths))]  # myth card start; the brand intro owns 0-2.6 s
    for i, m in enumerate(myths):
        idx = []
        for p, _ in m['parts']: idx.append(nin[0]); nin[0] += 1; inputs += ["-i", str(p)]
        fz = m['freeze']  # > 0: hold the last frame (and silence) for fz s
        fc.append(''.join(f"[{j}:v][{j}:a]" for j in idx) + f"concat=n={len(idx)}:v=1:a=1[mv{i}][mc{i}]")
        fc.append(f"[mc{i}]" + (f"apad=pad_dur={fz:.3f}" if fz else "anull") + f"[ma{i}]")
        fc.append(f"[mv{i}]settb=AVTB,fps=30,format=yuv420p" + (f",tpad=stop_mode=clone:stop_duration={fz:.3f}" if fz else '') + f"[v{i}]")
        for n, (p0t, p1t, txt) in enumerate(m['pins']):  # location pins, low in the game area
            pp = G / f"{sid}_pin{i}_{n}.png"; gfx.pin(txt, pp); ov.append((pp, 2950, T[i] + p0t, T[i] + p1t))
        chip = ('SECRET MYTH' if m['num'] == 'SECRET' else 'BONUS MYTH' if m['num'] == 'BONUS' else f"GTA 6 MYTH {m['num']}")
        if len(myths) > 1: chip += f"  ·  {i + 1}/{len(myths)}"
        tp = G / f"{sid}_t{i}.png"; gfx.title(chip, m['ttl'], tp); ov.append((tp, 1320, ct[i] + CARD_LEN - 0.2, min(sw[i + 1], end_ov)))
        vt = T[i] + m['st'] - 0.35 if m['v'] else None  # the long video's stamp slams in big ~0.3 s before it is detected: cover it from the start
        if m['v']:
            # clean picture: centred, low in the game area (off the faces, clear of YouTube's side buttons); else over the long video's stamp
            bp = G / f"{sid}_b{i}.png"; gfx.badge(m['v'], bp, centre=m['clean']); ov.append((bp, 2560 if m['clean'] else 2110, vt, min(sw[i + 1], end_ov)))
        if len(myths) > 1:
            done = [x['v'] for x in myths[:i]]
            p0 = G / f"{sid}_p{i}a.png"; gfx.pills(done + [None] * (len(myths) - i), i, p0); ov.append((p0, PILL_Y, ct[i] + CARD_LEN - 0.2, vt))  # with the title, after the card
            p1 = G / f"{sid}_p{i}b.png"; gfx.pills(done + [m['v']] + [None] * (len(myths) - i - 1), i, p1); ov.append((p1, PILL_Y, vt, min(sw[i + 1], end_ov)))
    vo, ao = "[v0]", "[ma0]"
    for i in range(1, len(myths)):
        fc.append(f"{vo}[v{i}]xfade=transition=smoothleft:duration={XF}:offset={T[i]:.3f}[vx{i}]"); vo = f"[vx{i}]"
        fc.append(f"{ao}[ma{i}]acrossfade=d={XF}:c1=tri:c2=tri[ax{i}]"); ao = f"[ax{i}]"
    for i, m in enumerate(myths):  # the myth card (same animation as the long video), smaller, centred at the top of the game area
        x0, y0, cw, ch = card_box(m['k']); w2 = int(cw * CARD_S) // 2 * 2
        j = nin[0]; nin[0] += 1; inputs += ["-i", str(G / f"card_{m['k']}.mov")]
        fc.append(f"[{j}:v]crop={cw}:{ch}:{x0}:{y0},scale={w2}:-2:flags=lanczos,format=yuva420p,setpts=PTS-STARTPTS+{ct[i]:.3f}/TB[c{j}]")
        fc.append(f"{vo}[c{j}]overlay={(2160 - w2) // 2}:{CARD_Y}:eof_action=pass:repeatlast=0[o{j}]"); vo = f"[o{j}]"
    for png, y, t0, t1 in ov:
        j = nin[0]; nin[0] += 1; inputs += ["-loop", "1", "-framerate", "30", "-t", f"{total:.2f}", "-i", str(png)]
        fc.append(f"{vo}[{j}:v]overlay=0:{y}:enable='between(t,{t0:.3f},{t1:.3f})'[o{j}]"); vo = f"[o{j}]"
    mf, moff = MUSIC[mus]; mj = nin[0]; nin[0] += 1; inputs += ["-ss", str(moff), "-i", str(W / 'music' / mf)]
    g = BED - MUSIC_LUFS[mf]
    fc.append(f"{ao}aformat=channel_layouts=stereo,asplit=2[pa][key]")
    fc.append(f"[{mj}:a]aformat=sample_rates=48000:channel_layouts=stereo,atrim=0:{total:.3f},volume={g:.1f}dB,afade=t=in:d=0.6,"
              f"afade=t=out:st={total - 1.6:.3f}:d=1.6,volume=5dB:enable='gte(t,{end_ov:.3f})'[mb]")
    fc.append("[mb][key]sidechaincompress=threshold=0.03:ratio=5:attack=20:release=450[md]")
    fc.append(f"[pa]afade=t=out:st={end_ov:.3f}:d=0.45[pf];[pf][md]amix=inputs=2:normalize=0:duration=first,alimiter=limit=0.84:level=false[aout]")
    fc.append(f"{vo}format=yuv420p[vout]")
    out = OUT / f"short-{sid}-{slug}-raw.mp4"
    run(["ffmpeg", "-nostdin", "-y", "-loglevel", "error", *inputs, "-filter_complex", ';'.join(fc), "-map", "[vout]", "-map", "[aout]",
         "-c:v", "hevc_nvenc", "-preset", "p6", "-tune", "hq", "-rc", "vbr", "-cq", "19", "-maxrate", "60M", "-bufsize", "120M", "-tag:v", "hvc1",
         "-c:a", "aac", "-b:a", "320k", "-ar", "48000", "-movflags", "+faststart", "-t", f"{total:.3f}", str(out)])
    json.dump(dict(total=total, T=T, myths=[dict(k=m['k'], dur=m['dur'], st=m['st']) for m in myths]), open(OUT / f"short-{sid}.json", 'w'), indent=1)
    print(sid, slug, f"{total:.1f}s", out)

if __name__ == '__main__':
    for sid in sys.argv[1:]: render(sid)
