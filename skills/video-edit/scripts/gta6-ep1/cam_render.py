"""Setup moment (final 9:56-10:46): the pause-menu blur also hid the camera box. Pieces 017-021 are redone with the camera (OBS box 2,1082 556x312)
shown large over the same blurred backdrop: it grows out of its corner, then the silent setup tour (source 773.6+) plays under the line
"ek baar mera setup dikhata hoon". Lengths and audio do not change. Ends before source 792.8, where the work laptop comes into view."""
import os, subprocess, sys
from render_episode import src, frames, ENC, W, H, FPS
from fx_render import P, run
os.makedirs('cam', exist_ok=True)
TOUR = 773.6; BW, BH, BX, BY = 2080, 1168, 240, 136        # final box
G = 18                                                      # frames the box takes to grow
def comp(bg, cam, t0, d, grow, tag=''):
    """filter text: backdrop [bg] + camera [cam] -> [o]. t0 = seconds into the menu piece, d = its length (keeps the old push-in)."""
    T = f'(t+{t0:.6f})'
    g = (f"[{bg}]setpts=N/{FPS}/TB,crop=1360:765:720:330,scale=w='trunc({W}*(1+0.08*{T}/{d:.3f})/2)*2':h='trunc({H}*(1+0.08*{T}/{d:.3f})/2)*2':eval=frame:flags=bicubic,"
         f"crop={W}:{H}:(in_w-{W})/2:(in_h-{H})/2,eq=brightness=-0.06[bk{tag}];")
    c = f"[{cam}]setpts=N/{FPS}/TB,crop=556:312:2:1082,hqdn3d=1.5:1.5:3:3,scale=1112:624:flags=lanczos,unsharp=5:5:0.6,pad=1120:628:4:2:color=0xC8F542"
    if grow:
        u = f'clip((t*{FPS}-4)/{G},0,1)'; s = f'(({u})*({u})*(3-2*({u})))'
        w = f'(560+{BW-560}*{s})'; x, y = f'({BX}*{s})', f'(1080+({BY}-1080)*{s})'
        return g + c + f",scale=w='trunc({w}/2)*2':h='trunc({w}*628/1120/2)*2':eval=frame:flags=bicubic[cm{tag}];[bk{tag}][cm{tag}]overlay=x='{x}':y='{y}':eval=frame,format=yuv420p"
    return g + c + f",scale={BW}:{BH}:flags=lanczos[cm{tag}];[bk{tag}][cm{tag}]overlay={BX}:{BY},format=yuv420p"
def out(pid, inp, g, n):
    o = f'cam/{pid}.mp4'
    if os.path.exists(o) and frames(o) == n: return
    run(['ffmpeg', '-hide_banner', '-v', 'error', '-y'] + inp + ['-filter_complex', g] + ENC + ['-frames:v', str(n), o + '.tmp.mp4'])
    assert frames(o + '.tmp.mp4') == n, (o, frames(o + '.tmp.mp4'), n); os.replace(o + '.tmp.mp4', o); print('cam', o, n, flush=True)
m1, m2 = P['018_menu'], P['020_menu']; n1, n2 = round(m1['dur'] * FPS), round(m2['dur'] * FPS); d1, d2 = m1['dur'], m2['dur']
out('018_menu', src(m1['a'], d1 + .2), f"[0:v]split[a][b];" + comp('a', 'b', 0, d1, True), n1)
out('020_menu', src(m2['a'], d2 + .2) + src(TOUR, d2 + .2), comp('0:v', '1:v', 0, d2, False), n2)
# the 2-frame joins: never show the raw pause menu
x = lambda a, b: f"[{a}]settb=1/{FPS},fps={FPS}[{a}t];[{b}]settb=1/{FPS},fps={FPS}[{b}t];[{a}t][{b}t]xfade=transition=fade:duration=0.066667:offset=0,format=yuv420p"
xf = P['017_xf']
out('017_xf', src(xf['a'], .2) + src(m1['a'], .2), f"[0:v]scale={W}:{H},setpts=N/{FPS}/TB,format=yuv420p[p];[1:v]split[a][b];" + comp('a', 'b', 0, d1, True) + '[q];' + x('p', 'q'), 2)
out('019_xf', src(m1['a'] + d1 - .1, .1) + src(m2['a'], .2) + src(TOUR, .2),
    "[0:v]split[a][b];" + comp('a', 'b', d1 - .1, d1, False, 'l') + '[p];' + comp('1:v', '2:v', 0, d2, False, 'r') + '[q];' + x('p', 'q'), 2)
xe = P['021_xf']
out('021_xf', src(m2['a'] + d2 - .1, .2) + src(TOUR + d2, .2) + src(xe['a2'], .2), comp('0:v', '1:v', d2 - .1, d2, False) + f'[p];[2:v]scale={W}:{H},setpts=N/{FPS}/TB,format=yuv420p[q];' + x('p', 'q'), 2)
print('CAM_DONE')
