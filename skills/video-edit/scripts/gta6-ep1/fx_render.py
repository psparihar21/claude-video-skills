"""Render the fx.json windows from the source, swap them into the existing pieces at keyframes (stream copy elsewhere),
concat -> episode_video_fx.mp4, mux with the unchanged episode audio -> ..\GTA6_EP1_final.new.mp4. Resumable."""
import json, os, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from render_episode import src, frames, ENC, W, H, FPS
HF = r'%USERPROFILE%\Videos\pipeline\GTA6-Ep1\templates\hf'; HERE = os.getcwd()
P = {p['id']: p for p in json.load(open('pieces.json'))}; X = json.load(open('fx.json')); os.makedirs('fx/seg', exist_ok=True); os.makedirs('fx/lt', exist_ok=True)
def run(c, **k):
    r = subprocess.run(c, capture_output=True, text=True, **k)
    if r.returncode: raise RuntimeError(f"{c[0]} failed: {r.stderr[-800:]}")

def lower_thirds():
    for e in [e for x in X for w in x['windows'] for e in w['fx'] if e['type'] == 'lt']:
        o = os.path.join(HERE, "fx", "lt", e["png"] + ".mov")
        if os.path.exists(o): continue
        v = o[:-4] + '.json'; json.dump({'text': e['text']}, open(v, 'w', encoding='utf-8'))
        run(['cmd', '/c', 'hyperframes', 'render', '-c', 'lower_third.html', '--format', 'mov', '--fps', '30', '--resolution', 'landscape-4k', '-o', o, '--variables-file', v, '--quiet'], cwd=HF, encoding='utf-8', errors='replace')
        assert os.path.exists(o), o; print('lt', e['text'], flush=True)

def zexpr(zs, k0, n='n'):
    """zoom factor per frame n: 1 outside, smoothstep in over 5 frames (0 if hard), out over 8 (0 if the piece ends there)"""
    ex = '1'
    for e in zs:
        a, b = e['f0'] - k0, e['f1'] - k0; i = '1' if e['hard'] else f'clip(({n}-{a}+1)/5,0,1)'; o = '1' if e['cut_out'] else f'clip(({b}-{n})/8,0,1)'
        s = lambda u: f'(({u})*({u})*(3-2*({u})))'
        ex += f"+between({n},{a},{b-1})*{e['z']-1:.4f}*{s(i)}*{s(o)}"
    return ex

def seg(pid, w):
    p = P[pid]; out = f"fx/seg/{pid}_{w['k0']}.mp4"; n = w['k1'] - w['k0']
    if os.path.exists(out) and frames(out) == n: return
    zs = [e for e in w['fx'] if e['type'] == 'zoom']; ls = [e for e in w['fx'] if e['type'] == 'lt']
    inp = src(p['a'] + w['k0'] / FPS, n / FPS + 0.2)
    g = f'[0:v]setpts=N/{FPS}/TB,scale={W}:{H}:flags=lanczos'
    if p['kind'] == 'menu':
        d = p['dur']; T = f"(t+{w['k0']/FPS:.6f})"
        g = (f"[0:v]setpts=N/{FPS}/TB,crop=1360:765:720:330,scale=w='trunc({W}*(1+0.08*{T}/{d:.3f})/2)*2':h='trunc({H}*(1+0.08*{T}/{d:.3f})/2)*2':eval=frame:flags=bicubic,crop={W}:{H}:(in_w-{W})/2:(in_h-{H})/2")
    if zs:
        # scale counts frames from 1, crop from 0
        z = zexpr(zs, w['k0']); z1 = zexpr(zs, w['k0'], '(n-1)'); sw, sh = f'trunc({W}*({z1})/2)*2', f'trunc({H}*({z1})/2)*2'; zw, zh = f'trunc({W}*({z})/2)*2', f'trunc({H}*({z})/2)*2'
        ax = '+'.join(f"between(n,{e['f0']-w['k0']},{e['f1']-w['k0']-1})*{e['ax']}" for e in zs); ay = '+'.join(f"between(n,{e['f0']-w['k0']},{e['f1']-w['k0']-1})*{e['ay']}" for e in zs)
        g += f",scale=w='{sw}':h='{sh}':eval=frame:flags=lanczos,crop={W}:{H}:x='({ax})*({zw}-{W})':y='({ay})*({zh}-{H})'"
    g += '[b0]'
    for i, e in enumerate(ls):
        inp += ['-itsoffset', f"{(e['f0']-w['k0'])/FPS:.6f}", '-i', f"fx/lt/{e['png']}.mov"]
        g += f';[{i+1}:v]scale={W}:{H}:flags=lanczos,format=yuva444p[o{i}];[b{i}][o{i}]overlay=eof_action=pass[b{i+1}]'
    g += f';[b{len(ls)}]format=yuv420p'
    run(['ffmpeg', '-hide_banner', '-v', 'error', '-y'] + inp + ['-filter_complex', g] + ENC + ['-frames:v', str(n), out + '.tmp.mp4'])
    assert frames(out + '.tmp.mp4') == n, (out, n); os.replace(out + '.tmp.mp4', out); print('seg', out, n, flush=True)

def splice(x):
    """existing piece cut at the window keyframes by stream copy, windows replaced"""
    cuts = sorted({k for w in x['windows'] for k in (w['k0'], w['k1']) if 0 < k < x['n']}); parts = []
    if cuts:
        run(['ffmpeg', '-hide_banner', '-v', 'error', '-y', '-i', f"pieces/{x['id']}.mp4", '-map', '0:v', '-c', 'copy', '-f', 'segment', '-segment_frames', ','.join(map(str, cuts)),
             '-reset_timestamps', '1', '-segment_format', 'mp4', f"fx/seg/{x['id']}_part%02d.mp4"])
        parts = [f"fx/seg/{x['id']}_part{i:02d}.mp4" for i in range(len(cuts) + 1)]
    else: parts = [f"pieces/{x['id']}.mp4"]
    b = [0] + cuts + [x['n']]; rep = {w['k0']: f"fx/seg/{x['id']}_{w['k0']}.mp4" for w in x['windows']}; res = []
    for i, f in enumerate(parts):
        assert frames(f) == b[i + 1] - b[i], (f, frames(f), b[i + 1] - b[i])
        res.append(rep.get(b[i], f))
        if b[i] in rep: assert frames(res[-1]) == b[i + 1] - b[i]
    return res

def main():
    lower_thirds()
    with ThreadPoolExecutor(3) as ex: list(ex.map(lambda a: seg(*a), [(x['id'], w) for x in X for w in x['windows']]))
    if '--segs' in sys.argv: return print('SEGS_DONE')
    sp = {x['id']: splice(x) for x in X}
    with open('fx/list.txt', 'w') as f:
        for p in json.load(open('pieces.json')):
            for q in sp.get(p['id'], [f"pieces/{p['id']}.mp4"]): f.write(f"file '../{q}'\n")
    run(['ffmpeg', '-hide_banner', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', 'fx/list.txt', '-c', 'copy', 'episode_video_fx.mp4'])
    want = sum(round(p['dur'] * FPS) for p in P.values()); got = frames('episode_video_fx.mp4'); assert got == want, (got, want)
    run(['ffmpeg', '-hide_banner', '-v', 'error', '-y', '-i', 'episode_video_fx.mp4', '-i', 'episode_audio.m4a', '-map', '0:v', '-map', '1:a', '-c', 'copy', '-shortest', '-movflags', '+faststart', r'..\GTA6_EP1_final.new.mp4'])
    print('FX_DONE', got, flush=True)
if __name__ == '__main__': main()
