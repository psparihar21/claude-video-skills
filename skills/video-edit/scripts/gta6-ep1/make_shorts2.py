"""Shorts v2 (user feedback 2026-11-20: v1 too short, stopped mid-way, not interesting, all from the start).
Each Short is one complete mini-story from across the whole episode (setup -> action -> payoff), 50-62 s,
cut only between dialogue lines (in-game dialogue from game_dialogue.json, your voice from shorts2/transcript.roman.json).
Per-clip layout (crop = centre 9:16 for third-person gameplay, fill = blurred background for cutscenes / two-shots),
a hook line on top for the first 3 s, burned captions (your Hinglish or the English game dialogue, profanity masked),
brand_wrap short, -14 LUFS. usage: make_shorts2.py [n ...]"""
import json, os, re, subprocess, sys, numpy as np, soundfile as sf
sys.path.insert(0, os.path.dirname(__file__))
from make_shorts import SRC, OUT, BRAND, SR, FPS, ts, q
def C(a, b, lay='crop', vo=None): return dict(a=a, b=b, lay=lay, vo=vo)
SHORTS = [   # v3 2026-11-20: user asked for ~2 min each
 dict(n=1, title="My First Ever GTA Is GTA 6 – Real Reactions", cap='user', hook=None, clips=[
     C(11.9, 13.8, 'fill'), C(43.3, 49.6, 'fill'), C(210.0, 222.0, 'fill', vo=188.9), C(636.4, 662.0, 'fill'),
     C(1004.4, 1015.0, 'crop', vo=1019.6), C(1590.0, 1617.2), C(1720.0, 1740.3), C(1760.0, 1789.0, 'fill')]),
 dict(n=2, title="How Lucia Ended Up in Prison | GTA 6", cap='game', hook="HOW SHE ENDED UP|IN PRISON", clips=[
     C(1063.7, 1098.95, 'fill'), C(1099.2, 1148.4, 'fill'), C(1159.3, 1167.7, 'fill'), C(1176.2, 1219.0, 'fill')]),
 dict(n=3, title="This Swamp Raid in GTA 6 Went Crazy", cap=None, hook="SWAMP RAID|GONE WRONG", clips=[
     C(2738.0, 2746.0), C(2806.0, 2841.0), C(2865.3, 2903.8), C(2915.2, 2931.8), C(2940.6, 2955.0), C(2959.4, 2976.0)]),
 dict(n=4, title="My First Flight in GTA 6 Ended Like This…", cap='game', hook="MY FIRST FLIGHT|IN GTA 6...", clips=[
     C(3011.0, 3033.5), C(3041.6, 3071.0), C(3071.0, 3099.5, 'fill'), C(3101.3, 3147.0)]),
 dict(n=5, title="GTA 6 Highway Rampage Ends in WASTED", cap=None, hook="MY FIRST FREE ROAM|IN GTA 6", clips=[
     C(4750.0, 4770.0), C(4794.0, 4812.0), C(4827.0, 4851.0), C(4870.0, 4886.0), C(4925.0, 4941.0), C(5471.5, 5476.0), C(5520.0, 5540.0)]),
 dict(n=6, title="I Jumped Off a Penthouse in GTA 6", cap=None, hook="WALKED INTO A|LUXURY HOTEL...", clips=[
     C(5629.0, 5645.0), C(5664.0, 5700.0), C(5715.0, 5734.0), C(5764.0, 5790.0), C(5790.0, 5819.0)]),
 dict(n=7, title="Stole a Cop Car in GTA 6… Big Mistake", cap='game', hook="NIGHT CHASE|WITH THE COPS", clips=[
     C(7210.4, 7221.5), C(7226.0, 7256.0), C(7280.0, 7298.0), C(7328.0, 7346.0), C(7590.0, 7600.0), C(7636.0, 7679.0)]),
]
BAD = [(r'(?i)fuck', 'f**k'), (r'(?i)shit', 'sh*t'), (r'(?i)motherf\*\*ker', 'mf'), (r'(?i)bastard', 'b*stard')]
def clean(t):
    for a, b in BAD: t = re.sub(a, b, t)
    return t

def header():
    return """[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 0
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Cap,Arial Black,72,&H00FFFFFF,&H00FFFFFF,&H00000000,&H64000000,-1,0,0,0,100,100,0,0,1,7,3,2,80,140,560,1
Style: Hook,Arial Black,88,&H00FFFFFF,&H00FFFFFF,&H00000000,&H64000000,-1,0,0,0,100,100,0,0,1,8,4,8,70,130,700,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""

def words_for(kind):
    if kind == 'user':
        return [dict(t=w['text'], s=w['start'], e=w['end']) for w in json.load(open('shorts2/transcript.roman.json', encoding='utf-8'))]
    out = []
    for seg in json.load(open('game_dialogue_all.json')):
        for s, e, t in seg['words']: out.append(dict(t=t, s=s, e=e))
    return out

def build(S):
    final = f"{OUT}\\Short_{S['n']:02d}.mp4"
    if os.path.exists(final): print('skip', final); return
    tag = f"v2_{S['n']:02d}"; clips = [dict(c, a=q(c['a']), b=q(c['b'])) for c in S['clips']]
    mix = sf.SoundFile('mix_full.wav'); parts = []; caps = []; t0 = 0.0
    W = words_for(S['cap']) if S['cap'] else []
    for c in clips:
        n = round((c['b'] - c['a']) * FPS) * (SR // FPS)
        mix.seek(int(c['a'] * SR)); x = mix.read(n, dtype='float32')
        src0 = c['a']
        if c['vo'] is not None:   # your line laid over this picture; picture audio ducked -10 dB
            mix.seek(int(c['vo'] * SR)); v = mix.read(n, dtype='float32'); x = x * 0.316 + v; src0 = c['vo']
        f = int(0.03 * SR); r = np.linspace(0, 1, f, dtype=np.float32)[:, None]; x[:f] *= r; x[-f:] *= r[::-1]; parts.append(x)
        d = n / SR
        caps += [dict(w, s=t0 + w['s'] - src0, e=t0 + w['e'] - src0) for w in W if src0 - 0.05 <= w['s'] and w['e'] <= src0 + d + 0.05]
        t0 += d
    au = np.concatenate(parts); au[-int(0.25 * SR):] *= np.linspace(1, 0, int(0.25 * SR), dtype=np.float32)[:, None]
    sf.write(f'shorts2/{tag}.wav', au, SR, subtype='FLOAT'); dur = len(au) / SR
    ev = []
    for i in range(0, len(caps), 3):
        ch = caps[i:i + 3]
        for j, w in enumerate(ch):
            st = w['s']; en = ch[j + 1]['s'] if j + 1 < len(ch) else w['e'] + 0.2
            txt = ' '.join(("{\\c&H0042F5C8&}" + clean(x['t']).upper() + "{\\c&H00FFFFFF&}") if k == j else clean(x['t']).upper() for k, x in enumerate(ch))
            ev.append(f"Dialogue: 0,{ts(max(0, st))},{ts(min(dur, max(en, st + 0.05)))},Cap,,0,0,0,,{txt}")
    if S['hook']: ev.append(f"Dialogue: 1,{ts(0.1)},{ts(3.0)},Hook,,0,0,0,,{{\\fad(120,200)}}{S['hook'].replace('|', chr(92) + 'N')}")
    open(f'shorts2/{tag}.ass', 'w', encoding='utf-8').write(header() + '\n'.join(ev) + '\n')
    ins, ch = [], []
    for k, c in enumerate(clips):
        ins += ['-c:v', 'libdav1d', '-ss', f"{c['a']:.4f}", '-t', f"{c['b'] - c['a']:.4f}", '-i', SRC]
        if c['lay'] == 'crop':
            ch.append(f'[{k}:v]crop=810:1440:(iw-810)/2:0,scale=1080:1920:flags=lanczos,setsar=1,fps={FPS}[v{k}]')
        else:
            ch.append(f'[{k}:v]split[a{k}][b{k}];[a{k}]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,gblur=sigma=40,eq=brightness=-0.12[g{k}];'
                      f'[b{k}]scale=1080:-2:flags=lanczos[f{k}];[g{k}][f{k}]overlay=0:(H-h)/2,setsar=1,fps={FPS}[v{k}]')
    ai = len(clips)
    g = (';'.join(ch) + ';' + ''.join(f'[v{k}]' for k in range(len(clips))) + f'concat=n={len(clips)}:v=1:a=0,subtitles=shorts2/{tag}.ass,format=yuv420p[v];'
         f'[{ai}:a]alimiter=limit=0.42:attack=5:release=150:level=disabled[a]')
    subprocess.run(['ffmpeg', '-hide_banner', '-v', 'error', '-y'] + ins + ['-i', f'shorts2/{tag}.wav', '-filter_complex', g, '-map', '[v]', '-map', '[a]',
        '-c:v', 'hevc_nvenc', '-preset', 'p5', '-tune', 'hq', '-rc', 'vbr', '-cq', '19', '-b:v', '0', '-tag:v', 'hvc1', '-r', str(FPS),
        '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-c:a', 'pcm_s16le', '-t', f'{dur:.4f}', f'shorts2/{tag}_raw.mov'], check=True)
    subprocess.run(['powershell', '-NoProfile', '-ExecutionPolicy', 'Bypass', '-File', BRAND, '-Video', os.path.abspath(f'shorts2/{tag}_raw.mov'),
                    '-Mode', 'short', '-Note', 'GTA 6', '-Kind', 'gameplay', '-Out', os.path.abspath(f'shorts2/{tag}_brand.mp4')], check=True)
    o = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', f'shorts2/{tag}_brand.mp4', '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json', '-f', 'null', '-'], capture_output=True, text=True).stderr
    m = json.loads(re.search(r'\{[^{}]*"input_i"[^{}]*\}', o).group(0))
    ln = (f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={m['input_i']}:measured_TP={m['input_tp']}:measured_LRA={m['input_lra']}"
          f":measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true,alimiter=limit=0.79:level=disabled")
    subprocess.run(['ffmpeg', '-hide_banner', '-v', 'error', '-y', '-i', f'shorts2/{tag}_brand.mp4', '-map', '0:v', '-map', '0:a', '-c:v', 'copy', '-af', ln,
                    '-ar', '48000', '-c:a', 'aac', '-b:a', '320k', '-movflags', '+faststart', final], check=True)
    print('SHORT_DONE', S['n'], f'{dur:.1f}s', flush=True)

if __name__ == '__main__':
    pick = [int(a) for a in sys.argv[1:]] or [s['n'] for s in SHORTS]
    for S in SHORTS:
        if S['n'] in pick: build(S)
