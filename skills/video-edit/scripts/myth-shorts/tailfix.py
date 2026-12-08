"""tailfix.py ID ... -> work-tailfix/out/short-ID-slug.mp4: re-ends a finished myth Short (user 2026-12-05: "cut was stopped while i was
saying myth confirmed", "frame got stuck", "two confirmed stickers").
The old render cut the last range END_CUT = 1 s early, so the voice stopped mid-sentence, and the end card started right there.
New ending, built on the finished Short (the head is kept frame for frame up to the switch):
  voice: the original recording's game + mic tracks (gains fitted to the Short's own audio) from the old fade point to the long video's
         range end R + 0.35 s, so the sentence finishes (no long-video wipe sound, nothing of the next myth);
  music: the same file continued from the exact position (Short t = file t + moff - 0.01), ducked under the voice like the render;
  picture: the original recording running on (same 9:16 layout), same title / progress dots / centred badge, a 0.6 s beat, then the
           brand end card (outro_short.mov, rendered once) with its sound, like brand_wrap.
  01 / 05 (the OBS picture goes black after "wasted"; the long video held a still with its own stamp): from just before the badge the game
           area is a clean "wasted" frame from the recording with a slow push-in, the facecam stays live.
Needs offsets.json (offsets.py) and timing.json (timing.py)."""
import sys, json, subprocess, numpy as np
sys.path.insert(0, r"%USERPROFILE%\.claude\skills\video-edit\scripts\myth-shorts")
from plan import M, SHORTS, MUSIC
import gfx
from pathlib import Path
sys.stdout.reconfigure(encoding='utf-8')
W = Path(r"%USERPROFILE%\Videos\pipeline\GTA6-Myths\work-tailfix"); OUTD = W / 'out'; G = W / 'gfx'; OUTD.mkdir(exist_ok=True); G.mkdir(exist_ok=True)
SH = Path(r"%USERPROFILE%\Videos\pipeline\GTA6-Myths\UPLOAD\Shorts")
FINAL = r"%USERPROFILE%\Videos\pipeline\GTA6-Myths\UPLOAD\GTA6-Myths-final-4K.mp4"
OBS = r"%USERPROFILE%\Videos\PS5 Recordings\PS5 2026-11-30 22-52-21.mp4"
SFX = Path.home() / '.claude/skills/video-edit/brand/sfx/outro_short.wav'; OUTRO = W / 'outro_short.mov'
CAM, CAMH, GAMEX, GAMEW = (634, 382, 4, 956), 1300, 1001, 1837  # same crops as render_short.py
FPS, HOLD, VTAIL, TAIL, OLEN = 30, 0.6, 0.35, 3.65, 3.6
PIC = {'01': (-0.70, -0.45, -3.0), '05': (-1.10, -1.05, -6.0)}  # picture switch, badge on (s from the old cut), still frame (s from R)
WHOOSH = {'02': -0.34}  # wipe sound starts this many s before R (found by matching transition.wav; 01/10/16 start at or after R)
TIM = json.load(open(W / 'timing.json')); OFF = json.load(open(W / 'offsets.json'))
fr = lambda t: round(t * FPS) / FPS

def pcm(p, a, d, sr, tr='0:a:0', ch=1):
    r = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-ss", f"{a:.4f}", "-t", f"{d:.4f}", "-i", str(p), "-map", tr, "-ac", str(ch), "-ar", str(sr),
                        "-f", "f32le", "-"], capture_output=True).stdout
    x = np.frombuffer(r, np.float32).astype(np.float64); return x.reshape(-1, ch) if ch > 1 else x

def wav(path, x, sr=48000):
    x = np.atleast_2d(x.T).T if x.ndim == 1 else x
    subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-f", "f32le", "-ar", str(sr), "-ac", str(x.shape[1]), "-i", "-", str(path)],
                   input=x.astype(np.float32).tobytes(), check=True)

def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True, encoding='utf-8', errors='replace')
    if r.returncode: raise RuntimeError(' '.join(map(str, cmd))[:400] + '\n' + r.stderr[-2000:])
    return r.stdout + r.stderr

def fix(sid):
    _, slug, keys, mus, _ = next(s for s in SHORTS if s[0] == sid)
    tm, of = TIM[sid], OFF[sid]; F = next(SH.glob(f"short-{sid}-*.mp4"))
    D, R, d, tc, off = tm['D'], tm['R'], tm['d'], tm['tcut'], of['off']
    mf, moff = MUSIC[mus]; MF = W / 'music' / mf; ms = moff - 0.01  # music file time = Short time + ms
    t_s = fr(tc - 0.12)                       # where the old fade-out of the voice started
    Ts, Te = t_s - d, R                       # voice extension in final time: to the long video's range end (a word end)
    E = Te - Ts; ec = fr(t_s + E + HOLD); N = fr(ec + TAIL)
    t_pic = fr(tc + PIC[sid][0]) if sid in PIC else t_s
    vt = (tc + PIC[sid][1] - t_pic) if sid in PIC else 0.0  # badge start inside the new tail
    Lp, La = N - t_pic, N - t_s

    # --- gains, at 8 kHz mono: music level in the Short (old tail = music only; +5 dB under the old end card)
    sr = 8000; a0, a1 = tc + 0.6, D - 1.8
    f = pcm(F, a0, a1 - a0, sr); m = pcm(MF, a0 + ms, a1 - a0, sr); n = min(len(f), len(m)); f, m = f[:n], m[:n]
    tt = a0 + np.arange(n) / sr; m = m * np.where(tt >= D - TAIL, 10 ** 0.25, 1.0)
    Gf = float((f * m).sum() / (m * m).sum()); rm = float(np.corrcoef(f, Gf * m)[0, 1])  # check only
    Gm = 10 ** ((-24.0 - {'Hyperfun.mp3': -19.1, 'Funkorama.mp3': -16.1}[mf]) / 20)  # the render's own bed gain (BED - MUSIC_LUFS); fits agree within 0.3 dB where clean
    # voice: the Short's sound before the old fade = k * the long video's sound + c * music (the render used the long video's sound as is)
    w0, w1 = t_s - 1.5, t_s - 0.02
    f = pcm(F, w0, w1 - w0, sr); q = pcm(FINAL, w0 - d - 0.03, w1 - w0 + 0.06, sr)
    cc = [np.corrcoef(f, q[i:i + len(f)])[0, 1] for i in range(0, len(q) - len(f))]; j = int(np.argmax(cc))
    d -= j / sr - 0.03; Ts = t_s - d  # sample-exact for the join
    q = q[j:j + len(f)]; mm = pcm(MF, w0 + ms, w1 - w0, sr)
    n = min(map(len, (f, q, mm))); A = np.stack([q[:n], mm[:n]], 1)
    coef, *_ = np.linalg.lstsq(A, f[:n], rcond=None); rv = float(np.corrcoef(f[:n], A @ coef)[0, 1])
    print(f"{sid} t_s {t_s:.3f} voice +{E:.2f}s new end {N:.2f} (was {D:.2f})  music r {rm:.2f} fit G {Gf:.3f} used {Gm:.3f}  voice fit r {rv:.2f} k {coef[0]:.3f}", flush=True)
    assert rv > 0.7, 'fit too weak, look at this one'

    # --- tail audio (48 kHz): the long video's own sound to R (its last word), music continued, ducking + end card like render_short / brand_wrap
    SR = 48000
    v = pcm(FINAL, Ts + 0.010, E, SR, ch=2)  # +10 ms: measured on 01/02, the read came back 10 ms early (checkjoin.py: lag 0 after this)
    if sid in WHOOSH:  # the long video's wipe sound (brand sfx transition.wav, mixed at unity) starts inside the last words: subtract it
        tw = pcm(SFX.parent / 'transition.wav', 0, 2, SR, ch=2); p0 = int((R + WHOOSH[sid] - Ts) * SR) - int(0.21 * SR)
        best = max(range(p0 - 1920, p0 + 1920), key=lambda p: abs(np.sum(v[max(p, 0):p + len(tw), 0] * tw[:len(v) - p, 0])) / (np.linalg.norm(v[max(p, 0):p + len(tw), 0]) + 1e-9))
        seg = v[best:best + len(tw)]; tw = tw[:len(seg)]; gw = [float((seg[:, c] * tw[:, c]).sum() / (tw[:, c] ** 2).sum()) for c in (0, 1)]
        before = np.linalg.norm(seg); v[best:best + len(tw)] -= tw * np.array(gw); print(f"  wipe sound removed at R{best / SR + Ts - R:+.3f} gain {gw[0]:.2f}/{gw[1]:.2f}, level {20 * np.log10(np.linalg.norm(v[best:best + len(tw)]) / before):+.1f} dB")
    v = v * coef[0]; k = int(0.06 * SR); v[-k:] *= np.linspace(1, 0, k)[:, None]  # R is a word end: 60 ms against a click
    n = len(v); vx = np.zeros((int(La * SR) + SR, 2)); vx[:n] = v
    mu = pcm(MF, t_s + ms, La + 1, SR, ch=2) * Gm; tt = t_s + np.arange(len(mu)) / SR
    mu *= np.where(tt >= N - TAIL, 10 ** 0.25, 1.0)[:, None]; mu *= np.clip((N - tt) / 1.6, 0, 1)[:, None]  # +5 dB under the card, 1.6 s fade-out
    L = min(len(vx), len(mu)); wav(G / f'{sid}_vx.wav', vx[:L]); wav(G / f'{sid}_mu.wav', mu[:L])
    run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", str(F), "-i", str(G / f'{sid}_mu.wav'), "-i", str(G / f'{sid}_vx.wav'), "-i", str(SFX), "-filter_complex",
         f"[0:a]aresample=48000,aformat=channel_layouts=stereo,atrim=end={t_s + 0.03:.4f}[a1];"
         f"[2:a]asplit=2[v1][key];[1:a][key]sidechaincompress=threshold=0.03:ratio=5:attack=20:release=450[md];"
         f"[v1][md]amix=inputs=2:normalize=0:duration=first,alimiter=limit=0.84:level=false[t0];"
         f"[3:a]aresample=48000,aformat=channel_layouts=stereo,adelay={int((N - OLEN - t_s) * 1000)}:all=1[sf];"
         f"[t0][sf]amix=inputs=2:normalize=0:duration=first,alimiter=limit=0.79:level=disabled,atrim=end={La:.4f}[t1];"
         f"[a1][t1]acrossfade=d=0.03:c1=tri:c2=tri[a]", "-map", "[a]", "-c:a", "pcm_f32le", str(G / f'{sid}_audio.wav')])

    # --- overlays (same art as the render)
    i = len(keys) - 1; k = keys[-1]; num, ttl, vd, _ = M[k]
    chip = 'SECRET MYTH' if num == 'SECRET' else 'BONUS MYTH' if num == 'BONUS' else f"GTA 6 MYTH {num}"
    if len(keys) > 1: chip += f"  \u00b7  {i + 1}/{len(keys)}"
    ins = ["-i", str(F), "-ss", f"{t_pic - d + off:.3f}", "-t", f"{Lp + 0.2:.3f}", "-i", OBS, "-i", str(OUTRO)]; ov = []
    tp = G / f'{sid}_t.png'; gfx.title(chip, ttl, tp); ov.append((tp, 1320, 0.0))
    if len(keys) > 1: pp = G / f'{sid}_p.png'; gfx.pills([M[x][2] for x in keys], i, pp); ov.append((pp, 1980, 0.0))
    if vd: bp = G / f'{sid}_b.png'; gfx.badge(vd, bp, centre=True); ov.append((bp, 2560, vt))
    for p, _, _ in ov: ins += ["-loop", "1", "-framerate", str(FPS), "-t", f"{Lp + 0.2:.3f}", "-i", str(p)]
    cw, ch, cx, cy = CAM; gh = 3840 - CAMH; end_ov = ec - t_pic + 0.5  # title/badge stay until the end card's circle wipe has covered them (else 0.3 s of bare game)
    fc = [f"[0:v]trim=end={t_pic:.4f},setpts=PTS-STARTPTS,format=yuv420p[h]",
          f"[1:v]scale=3840:2160:flags=lanczos,format=yuv420p,split=2[f][g]",
          f"[f]crop={cw}:{ch}:{cx}:{cy},scale=2160:{CAMH}:flags=lanczos,unsharp=5:5:0.7,setsar=1[cam]"]
    if sid in PIC:  # clean still of the wasted screen, slow push-in
        R0 = R + PIC[sid][2] + off; st = G / f'{sid}_still.png'
        run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-ss", f"{R0:.3f}", "-i", OBS, "-frames:v", "1", "-vf", f"scale=3840:2160:flags=lanczos,crop={GAMEW}:2160:{GAMEX}:0,scale=2160:{gh}:flags=lanczos", str(st)])
        j = 3 + len(ov); ins += ["-loop", "1", "-framerate", str(FPS), "-t", f"{Lp + 0.2:.3f}", "-i", str(st)]
        fc += [f"[g]nullsink", f"[{j}:v]scale=w='trunc(2160*(1+0.12*t/{Lp:.3f})/2)*2':h=-2:eval=frame:flags=bicubic,crop=2160:{gh},setsar=1,format=yuv420p[game]"]
    else:
        fc.append(f"[g]crop={GAMEW}:2160:{GAMEX}:0,scale=2160:{gh}:flags=lanczos,setsar=1[game]")
    fc.append(f"[cam][game]vstack=inputs=2,drawbox=x=0:y={CAMH - 6}:w=2160:h=12:color=0xD6FF3A:t=fill,fps={FPS},format=yuv420p,trim=end={Lp:.4f},setpts=PTS-STARTPTS[t0]")
    cur = "[t0]"
    for n_, (p, y, t0) in enumerate(ov):
        fc.append(f"{cur}[{3 + n_}:v]overlay=0:{y}:enable='between(t,{t0:.3f},{end_ov:.3f})'[o{n_}]"); cur = f"[o{n_}]"
    fc.append(f"[2:v]setpts=PTS-STARTPTS+{Lp - OLEN:.3f}/TB[oc]")
    fc.append(f"{cur}[oc]overlay=0:0:eof_action=pass:format=auto,format=yuv420p[t]")
    fc.append("[h][t]concat=n=2:v=1:a=0[v]")
    out = OUTD / F.name
    run(["ffmpeg", "-nostdin", "-y", "-v", "error", *ins, "-i", str(G / f'{sid}_audio.wav'), "-filter_complex", ';'.join(fc),
         "-map", "[v]", "-map", f"{len([x for x in ins if x == '-i'])}:a", "-c:v", "hevc_nvenc", "-preset", "p6", "-tune", "hq", "-rc", "vbr", "-cq", "17",
         "-maxrate", "80M", "-bufsize", "160M", "-tag:v", "hvc1", "-pix_fmt", "yuv420p", "-r", str(FPS), "-c:a", "aac", "-b:a", "320k", "-ar", "48000",
         "-movflags", "+faststart", "-t", f"{N:.3f}", str(out)])
    lo = run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(out), "-af", "ebur128=peak=true", "-f", "null", "-"])
    I = [l.strip() for l in lo.splitlines() if l.strip().startswith(('I:', 'Peak:'))][-2:]
    json.dump(dict(t_s=t_s, t_pic=t_pic, ec=ec, N=N, E=E), open(G / f'{sid}_tail.json', 'w'))
    print(sid, out.name, f"{N:.2f}s", I, flush=True)

if __name__ == '__main__':
    for sid in sys.argv[1:] or [s[0] for s in SHORTS]: fix(sid)
