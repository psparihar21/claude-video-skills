"""Friday-plan Short v4 (v3 minus the welcome/hand part, ending through the bottle throw, head kept in frame): stabilized phone shots (stab/R1-R4 from stab.sh), speed ramps instead of jump cuts,
dissolves between TV shots, zoom into the TV for the beer scene, synced audio. Then brand_wrap adds the end card.
Run: <faceless .venv python> build3.py  -> v4_nobrand.mp4
"""
import os, subprocess

os.chdir(os.path.dirname(os.path.abspath(__file__)))
W, H, FPS = 1080, 1920, 30
CAP = "%USERPROFILE%/Videos/GTA6 Recordings/GTA6 2026-12-03 20-31-33.mp4"
REEL = "reel/car_girl_dUKyH1NyRn8.mp4"
PHONE = "%USERPROFILE%/Videos/PS5 Recordings/VID_20261204_223417714.mp4"
SFX = "sfx/ps5_startup.wav"
WHOOSH = os.path.expanduser("~/.claude/skills/video-edit/brand/sfx/transition.wav").replace("\\", "/")
GRADE = "eq=contrast=1.05:saturation=1.12,scale=out_range=tv:out_color_matrix=bt709,format=yuv420p"
ENC = ["-c:v", "h264_nvenc", "-preset", "p6", "-rc", "vbr", "-cq", "16", "-b:v", "0", "-pix_fmt", "yuv420p", "-color_range", "tv", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-an"]
os.makedirs("seg4", exist_ok=True)


def ff(*args):
    subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", *args], check=True)


def ramp(keys):
    """keys [(t_in, speed)], speed eases linearly (as 1/speed) between keys.
    Returns setpts expression (input seconds T -> output seconds), mapping f, output length."""
    ks = [(t, 1.0 / s) for t, s in keys]
    segs, o = [], 0.0
    for (t0, r0), (t1, r1) in zip(ks, ks[1:]):
        a = (r1 - r0) / (t1 - t0)
        segs.append((t0, t1, o, r0, a))
        o += r0 * (t1 - t0) + 0.5 * a * (t1 - t0) ** 2

    def f(t):
        for t0, t1, o0, r0, a in segs:
            if t <= t1:
                d = t - t0
                return o0 + r0 * d + 0.5 * a * d * d
        return o

    e = None
    for t0, t1, o0, r0, a in reversed(segs):
        q = f"({o0:.6f}+{r0:.6f}*(T-{t0:.4f})+{0.5 * a:.6f}*(T-{t0:.4f})*(T-{t0:.4f}))"
        e = q if e is None else f"if(lt(T\\,{t1:.4f})\\,{q}\\,{e})"
    return e, f, o


def ramped(name, src, keys, post):
    e, f, length = ramp(keys)
    n = round(length * FPS)
    vf = f"trim=start={keys[0][0]}:end={keys[-1][0]},setpts={e}/TB,fps={FPS},{post}"
    ff("-i", src, "-vf", vf, "-frames:v", str(n), *ENC, f"seg4/{name}.mp4")
    return f, n / FPS


FIT = f"scale={W}:{H}:flags=lanczos,setsar=1,{GRADE}"

# A: reel question, hard cut into S1 (the joke beat)
ff("-i", REEL, "-vf", f"scale={W}:{H}:flags=lanczos:out_range=tv:out_color_matrix=bt709,setsar=1,fps={FPS},format=yuv420p", "-frames:v", "87", *ENC, "seg4/A.mp4")
dA = 87 / FPS

# S1 (R1 = phone 1.4+): press, light, ramp to food, ramp up to the TV PS logo. Small punch-in on the first 9 frames.
PUNCH = (f"zoompan=z='if(lt(in\\,9)\\,1.07-0.07*in/9\\,1)':x='iw/2-iw/zoom/2':y='ih/2-ih/zoom/2'"
         f":d=1:s={W}x{H}:fps={FPS},setsar=1,{GRADE}")
f1, d1 = ramped("S1", "stab/R1.mp4",
                [(0.25, 1), (1.9, 1), (2.2, 5), (5.0, 5), (5.4, 1), (7.5, 1), (7.8, 3), (9.3, 3), (9.7, 1), (12.2, 1)], PUNCH)

# S2: only the GTA VI title on the TV (R2 11.0-12.6 = phone 31.5-33.1); user cut the welcome screen and hand (v3 0:11-0:19)
f2, d2 = ramped("S2", "stab/R2.mp4", [(11.0, 1), (12.6, 1)], FIT)

# S3 (R3 = phone 41.2+ = capture 12.2+): full intro at 1x, last 0.6 s zooms into the TV (anchored at the top, where the TV is)
n3 = round((14.7 - 0.1) * FPS)
ZIN = (f"zoompan=z='if(gt(in\\,{n3 - 18})\\,1+1.3*pow((in-{n3 - 18})/18\\,2)\\,1)'"
       f":x='iw/2-iw/zoom/2':y='max(0\\,0.19*ih-ih/zoom/2)':d=1:s={W}x{H}:fps={FPS},setsar=1,{GRADE}")
ff("-ss", "0.1", "-i", "stab/R3.mp4", "-vf", ZIN, "-frames:v", str(n3), *ENC, "seg4/S3.mp4")
d3 = n3 / FPS

# S4 (R5 = phone 125.9-143.6, stabilized with only a 3% zoom so his head stays in frame): beer, drink, bottle throw (142.2),
# starts zoomed 1.3x (anchored at the top) and eases out; the last frame is held 3.6 s under the channel end card
n4a = 522  # phone 126.0-143.4
HOLD = 108
n4 = n4a + HOLD
ZOUT = (f"zoompan=z='if(lt(in\\,15)\\,1+0.3*pow(1-in/15\\,2)\\,1)'"
        f":x='iw/2-iw/zoom/2':y='max(0\\,0.22*ih-ih/zoom/2)':d=1:s={W}x{H}:fps={FPS},setsar=1,{GRADE}")
ff("-ss", "0.1", "-i", "stab/R5.mp4", "-vf", ZOUT + f",tpad=stop_mode=clone:stop={HOLD}", "-frames:v", str(n4), *ENC, "seg4/S4.mp4")
d4 = n4 / FPS

X12, X23, X34 = 0.5, 0.5, 0.2  # dissolve lengths
tS1 = dA
tS2 = tS1 + d1 - X12
tS3 = tS2 + d2 - X23
tS4 = tS3 + d3 - X34
total = tS4 + d4

ff("-i", "seg4/A.mp4", "-i", "seg4/S1.mp4", "-i", "seg4/S2.mp4", "-i", "seg4/S3.mp4", "-i", "seg4/S4.mp4", "-filter_complex",
   "".join(f"[{i}:v]settb=1/{FPS},setpts=N/{FPS}/TB[i{i}];" for i in range(5)) +
   f"[i0][i1]concat=n=2:v=1:a=0,settb=1/{FPS}[a1];"
   f"[a1][i2]xfade=transition=fade:duration={X12}:offset={tS2:.4f}[a2];"
   f"[a2][i3]xfade=transition=fade:duration={X23}:offset={tS3:.4f}[a3];"
   f"[a3][i4]xfade=transition=fade:duration={X34}:offset={tS4:.4f}[v]",
   "-map", "[v]", *ENC, "seg4/video.mp4")

# the dissolves can drop a frame or two at the end: trim the sound to the real picture length
nv = int(subprocess.run(["ffprobe", "-v", "error", "-count_frames", "-select_streams", "v", "-show_entries",
                        "stream=nb_read_frames", "-of", "csv=p=0", "seg4/video.mp4"], capture_output=True, text=True).stdout.strip())
total = nv / FPS

# events
T_click = tS1 + f1(0.62)          # finger on the PS button
T_light = tS1 + f1(1.65)
T_hit = tS1 + f1(9.7)             # PS logo comes into view on the TV
T_title = tS2 + 0.25              # GTA VI title dissolving in
SW = 0.82                         # swell slowed (atempo, pitch kept) so it starts right after the click
ch0 = T_hit - (4.93 - 0.95) / SW  # swell (0.95-4.93 in the file) ends exactly on the logo, the hit plays at normal speed
tail_len = min(13.8 - 4.93, T_title + 0.2 - T_hit)
ch_len = (T_hit - ch0) + tail_len
print(f"len A {dA:.3f} S1 {d1:.3f} S2 {d2:.3f} S3 {d3:.3f} S4 {d4:.3f} total {total:.3f}")
print(f"starts S1 {tS1:.3f} S2 {tS2:.3f} S3 {tS3:.3f} S4 {tS4:.3f}")
print(f"click {T_click:.3f} light {T_light:.3f} hit {T_hit:.3f} swell {ch0:.3f} title {T_title:.3f} throw {tS4 + 142.25 - 126.0:.3f} card {total - 3.6:.3f}")

ms = lambda t: int(round(t * 1000))
ff("-i", REEL, "-i", SFX, "-i", SFX,
   "-ss", "3.6", "-t", "4.2", "-i", CAP,                       # 3 GTA VI title sound
   "-ss", f"{12.2 + 0.1:.3f}", "-t", f"{d3:.3f}", "-i", CAP,   # 4 intro music, synced to S3 (R3 t = capture t - 12.2)
   "-ss", "28.0", "-t", "16.9", "-i", CAP,                    # 5 loading track 2 under the beer (its first hit lands on the zoom)
   "-i", WHOOSH,                                               # 6 zoom transition
   "-ss", "142.1", "-t", "0.7", "-i", PHONE,                  # 7 the bottle throw, from the phone, cleaned
   "-filter_complex",
   f"[0:a]atrim=0:{dA},afade=t=out:st={dA - 0.06}:d=0.06,aresample=48000,volume=0.75[va];"
   f"[1:a]atrim=13.82:14.3,asetpts=PTS-STARTPTS,aresample=48000,volume=0.2,adelay={ms(T_click - 0.08)}:all=1[ck];"
   f"[2:a]aresample=48000,asplit[s1][s2];"
   f"[s1]atrim=0.95:4.93,asetpts=PTS-STARTPTS,atempo={SW}[sw];"
   f"[s2]atrim=4.93:{4.93 + tail_len:.3f},asetpts=PTS-STARTPTS[st];"
   f"[sw][st]concat=n=2:v=0:a=1,afade=t=out:st={ch_len - 0.6:.3f}:d=0.6,volume=1.25,adelay={ms(ch0)}:all=1[ch];"
   f"[3:a]aresample=48000,afade=t=in:d=0.6,afade=t=out:st=3.6:d=0.5,volume=4.0,adelay={ms(T_title - 1.0)}:all=1[sp];"
   f"[4:a]aresample=48000,afade=t=out:st={d3 - 0.4:.3f}:d=0.3,volume=1.8,adelay={ms(tS3)}:all=1[mu];"
   f"[5:a]aresample=48000,afade=t=in:d=0.3,afade=t=out:st=16.2:d=0.7,volume=4.8,adelay={ms(tS4)}:all=1[m2];"
   f"[6:a]aresample=48000,volume=0.6,adelay={ms(tS4 - 0.55)}:all=1[wh];"
   f"[7:a]aresample=48000,highpass=f=200,afftdn=nr=12,afade=t=in:d=0.02,afade=t=out:st=0.4:d=0.3,volume=5.0,adelay={ms(tS4 + 142.1 - 126.0)}:all=1[bt];"
   f"[va][ck][ch][sp][mu][m2][wh][bt]amix=inputs=8:normalize=0:duration=longest,apad=whole_dur={total:.3f},atrim=0:{total:.3f},aformat=channel_layouts=stereo[mix]",
   "-map", "[mix]", "-c:a", "pcm_s16le", "seg4/mix_raw.wav")

# loudness -14 LUFS / -1.5 dBTP, two-pass
r = subprocess.run(["ffmpeg", "-hide_banner", "-nostdin", "-i", "seg4/mix_raw.wav", "-af",
                    "loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"], capture_output=True, text=True)
import json, re
m = json.loads(re.search(r"\{[^{}]*\"input_i\"[^{}]*\}", r.stderr).group(0))
ff("-i", "seg4/mix_raw.wav", "-af",
   f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={m['input_i']}:measured_TP={m['input_tp']}:measured_LRA={m['input_lra']}"
   f":measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true,aresample=48000",
   "-c:a", "pcm_s16le", "seg4/mix.wav")
ff("-i", "seg4/video.mp4", "-i", "seg4/mix.wav", "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "256k",
   "-movflags", "+faststart", "v4_nobrand.mp4")
print("done v4_nobrand.mp4")
