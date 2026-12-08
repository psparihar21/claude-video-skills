"""Build the 7 Shorts: 1080x1920 30 fps, centre crop (third-person gameplay) or blurred-fill, burned Hinglish captions
(3 words, current word in volt), hook title on the no-voice Shorts, audio from the cleaned mix (no music),
then video-edit/brand/brand_wrap.ps1 -Mode short, then two-pass loudnorm to -14 LUFS / TP -1.5 (video stream copied).
Resumable: skips a Short whose final file exists. usage: make_shorts.py [index ...]"""
import json, os, re, subprocess, sys, numpy as np, soundfile as sf
SRC = r"%USERPROFILE%\Videos\PS5 Recordings\PS5 2026-11-18 23-59-15.mp4"
OUT = r"%USERPROFILE%\Videos\pipeline\GTA6-Ep1\shorts"
BRAND = os.path.expanduser(r"~\.claude\skills\video-edit\brand\brand_wrap.ps1")
SR, FPS = 48000, 30
SHORTS = [
 dict(n=1, title="GTA 6 Unlocked at Midnight on My 65\" TV", clips=[(11.9, 49.0)], layout='fill', cap=True),
 dict(n=2, title="I Thought GTA 6 Was Still a Cutscene", clips=[(636.0, 662.0)], layout='fill', cap=True),
 dict(n=3, title="GTA 6 Feels Like Red Dead, Not GTA", clips=[(993.0, 1018.0)], layout='crop', cap=True, voice=(1019.5, 1030.4, 0.3)),
 dict(n=4, title="There Was No Escaping This Cop in GTA 6", clips=[(1606.5, 1618.0), (1728.0, 1741.0), (1781.0, 1790.0)], layout='crop', cap=True),
 dict(n=5, title="GTA 6 Highway Chaos on Day One", clips=[(4763.5, 4769.0), (4874.0, 4886.0), (4930.0, 4942.0), (5104.0, 5110.0)], layout='crop', hook="GTA 6 PHYSICS\nARE INSANE"),
 dict(n=6, title="GTA 6 Swamp Shootout Is Insane", clips=[(2864.0, 2892.0), (2945.0, 2954.0)], layout='crop', hook="THIS SHOOTOUT\nIN GTA 6"),
 dict(n=7, title="Escaping by Seaplane in GTA 6", clips=[(3018.0, 3024.0), (3026.0, 3042.0), (3074.0, 3080.0), (3096.0, 3104.0)], layout='crop', hook="ESCAPING BY\nSEAPLANE"),
]
def q(t): return round(t * FPS) / FPS

def ass_header():
    return """[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 0
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Cap,Arial Black,76,&H00FFFFFF,&H00FFFFFF,&H00000000,&H64000000,-1,0,0,0,100,100,0,0,1,7,3,2,80,140,560,1
Style: CapF,Arial Black,76,&H00FFFFFF,&H00FFFFFF,&H00000000,&H64000000,-1,0,0,0,100,100,0,0,1,7,3,8,80,140,1300,1
Style: Hook,Arial Black,92,&H00FFFFFF,&H00FFFFFF,&H00000000,&H64000000,-1,0,0,0,100,100,0,0,1,8,3,2,90,150,520,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
def ts(t): h = int(t // 3600); m = int(t % 3600 // 60); s = t - h * 3600 - m * 60; return f"{h}:{m:02d}:{s:05.2f}"

def captions(words, segs, shift_voice=None, style='Cap'):
    """words in source time -> short time over the clip list (or shifted voice window); 3-word chunks, current word volt."""
    ev = []
    def map_t(t):
        if shift_voice:
            a, b, at = shift_voice
            return at + (t - a) if a <= t <= b else None
        o = 0
        for a, b in segs:
            if a <= t <= b: return o + t - a
            o += b - a
        return None
    W = [dict(w, s=map_t(w['start']), e=map_t(w['end'])) for w in words]
    W = [w for w in W if w['s'] is not None and w['e'] is not None]
    for i in range(0, len(W), 3):
        ch = W[i:i + 3]
        for j, w in enumerate(ch):
            st = w['s']; en = ch[j + 1]['s'] if j + 1 < len(ch) else w['e'] + 0.15
            txt = ' '.join(("{\\c&H0042F5C8&}" + x['text'].upper() + "{\\c&H00FFFFFF&}") if k == j else x['text'].upper() for k, x in enumerate(ch))
            ev.append(f"Dialogue: 0,{ts(st)},{ts(max(en, st + 0.05))},{style},,0,0,0,,{txt}")
    return ev

def build(S):
    final = f"{OUT}\\Short_{S['n']:02d}.mp4"
    if os.path.exists(final): print('skip', final); return
    os.makedirs(OUT, exist_ok=True); tag = f"sh{S['n']:02d}"
    segs = [(q(a), q(b)) for a, b in S['clips']]; dur = sum(b - a for a, b in segs)
    # audio
    mix = sf.SoundFile('mix_full.wav'); parts = []
    for a, b in segs:
        mix.seek(int(a * SR)); x = mix.read(round((b - a) * FPS) * (SR // FPS), dtype='float32')
        f = int(0.02 * SR); r = np.linspace(0, 1, f, dtype=np.float32)[:, None]; x[:f] *= r; x[-f:] *= r[::-1]; parts.append(x)
    au = np.concatenate(parts)
    if 'voice' in S:   # voice line laid over earlier gameplay (flagged in the plan); game ducked -10 dB under it
        va, vb, at = S['voice']; mix.seek(int(va * SR)); v = mix.read(int((vb - va) * SR), dtype='float32')
        i = int(at * SR); n = min(len(v), len(au) - i)
        au[i:i + n] = au[i:i + n] * 0.316 + v[:n]
    au = np.clip(au, -4, 4); au[-int(0.3 * SR):] *= np.linspace(1, 0, int(0.3 * SR), dtype=np.float32)[:, None]
    sf.write(f'shorts/{tag}.wav', au, SR, subtype='FLOAT')
    # captions / hook
    ev = []
    if S.get('cap'):
        words = json.load(open('shorts/transcript.roman.json', encoding='utf-8'))
        ev = captions(words, segs, S.get('voice'), 'CapF' if S['layout'] == 'fill' else 'Cap')   # fill: top-anchored under the picture band
    if S.get('hook'):
        ev.append(f"Dialogue: 1,{ts(0.15)},{ts(3.2)},Hook,,0,0,0,,{{\\fad(120,200)}}" + S['hook'].replace('\n', '\\N'))
    open(f'shorts/{tag}.ass', 'w', encoding='utf-8').write(ass_header() + '\n'.join(ev) + '\n')
    # picture
    ins, ch = [], []
    for k, (a, b) in enumerate(segs):
        ins += ['-c:v', 'libdav1d', '-ss', f'{a:.4f}', '-t', f'{b - a:.4f}', '-i', SRC]
        if S['layout'] == 'crop':
            ch.append(f'[{k}:v]crop=810:1440:(iw-810)/2:0,scale=1080:1920:flags=lanczos,setsar=1,fps={FPS}[v{k}]')
        else:
            ch.append(f'[{k}:v]split[a{k}][b{k}];[a{k}]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,gblur=sigma=40,eq=brightness=-0.12[g{k}];'
                      f'[b{k}]scale=1080:-2:flags=lanczos[f{k}];[g{k}][f{k}]overlay=0:(H-h)/2,setsar=1,fps={FPS}[v{k}]')
    ai = len(segs)
    g = (';'.join(ch) + ';' + ''.join(f'[v{k}]' for k in range(len(segs))) + f'concat=n={len(segs)}:v=1:a=0,subtitles=shorts/{tag}.ass,format=yuv420p[v];'
         f'[{ai}:a]alimiter=limit=0.42:attack=5:release=150:level=disabled[a]')   # game peaks reach +7 dBFS; limit before 16-bit
    subprocess.run(['ffmpeg', '-hide_banner', '-v', 'error', '-y'] + ins + ['-i', f'shorts/{tag}.wav', '-filter_complex', g, '-map', '[v]', '-map', '[a]',
        '-c:v', 'hevc_nvenc', '-preset', 'p5', '-tune', 'hq', '-rc', 'vbr', '-cq', '19', '-b:v', '0', '-tag:v', 'hvc1', '-r', str(FPS),
        '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-c:a', 'pcm_s16le', '-t', f'{dur:.4f}', f'shorts/{tag}_raw.mov'], check=True)
    subprocess.run(['powershell', '-NoProfile', '-ExecutionPolicy', 'Bypass', '-File', BRAND, '-Video', os.path.abspath(f'shorts/{tag}_raw.mov'),
                    '-Mode', 'short', '-Note', 'GTA 6', '-Kind', 'gameplay', '-Out', os.path.abspath(f'shorts/{tag}_brand.mp4')], check=True)
    o = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', f'shorts/{tag}_brand.mp4', '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json', '-f', 'null', '-'], capture_output=True, text=True).stderr
    m = json.loads(re.search(r'\{[^{}]*"input_i"[^{}]*\}', o).group(0))
    ln = (f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={m['input_i']}:measured_TP={m['input_tp']}:measured_LRA={m['input_lra']}"
          f":measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true,alimiter=limit=0.79:level=disabled")
    subprocess.run(['ffmpeg', '-hide_banner', '-v', 'error', '-y', '-i', f'shorts/{tag}_brand.mp4', '-map', '0:v', '-map', '0:a', '-c:v', 'copy', '-af', ln,
                    '-ar', '48000', '-c:a', 'aac', '-b:a', '320k', '-movflags', '+faststart', final], check=True)
    print('SHORT_DONE', S['n'], f'{dur:.1f}s', flush=True)

if __name__ == '__main__':
    pick = [int(a) for a in sys.argv[1:]] or [s['n'] for s in SHORTS]
    for S in SHORTS:
        if S['n'] in pick: build(S)
