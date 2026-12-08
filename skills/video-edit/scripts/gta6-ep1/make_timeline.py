"""FCPXML 1.9 + CMX3600 EDL of the long episode for DaVinci Resolve, from pieces.json.
V1 = source clips in final order (cold open, episode, end screen from templates/outro.mp4); V2 = the intro/thanks graphics (alpha .mov).
The 2-frame crossfades are written as plain cuts (each crossfade's two frames are split one per side), so record times match the final
within a frame per cut. Paused-backdrop pieces are listed with a marker; their crop/zoom is in the final render only."""
import json, os
from xml.sax.saxutils import escape
FPS = 30
SRC = r"%USERPROFILE%\Videos\PS5 Recordings\PS5 2026-11-18 23-59-15.mp4"
T = r"%USERPROFILE%\Videos\pipeline\GTA6-Ep1\templates"
OUT = r"%USERPROFILE%\Videos\pipeline\GTA6-Ep1"
P = json.load(open('pieces.json'))
def fr(t): return int(round(t * FPS))
clips = []   # [src, a_frames, b_frames, note]
for p in P:
    k = p['kind']
    if k == 'xf':
        clips[-1][2] += 1                                  # A side gets the first frame
        clips.append(['src', fr(p['a2']) + 1, fr(p['b2']), 'after crossfade']); continue
    src = 'outro' if k == 'endscreen' else 'src'
    a, b = fr(p['a']), fr(p['b'])
    note = p.get('note', '') or {'menu': 'paused frame: final uses blurred centre crop + slow zoom', 'intro': 'intro graphics on V2', 'thanks': 'thanks card on V2'}.get(k, '')
    if clips and clips[-1][0] == src and clips[-1][2] == a and not note and not clips[-1][3].startswith('cold'):
        clips[-1][2] = b
    else:
        clips.append([src, a, b, note])
def rt(f): return f"{f}/{FPS}s" if f else "0s"
def uri(p): return 'file:///' + p.replace('\\', '/').replace(' ', '%20')
src_dur = fr(7818.866667); outro_dur = fr(18.5)
x = ['<?xml version="1.0" encoding="UTF-8"?>', '<!DOCTYPE fcpxml>', '<fcpxml version="1.9">', '<resources>',
     f'<format id="r1" name="FFVideoFormat2560x1440p30" frameDuration="1/{FPS}s" width="2560" height="1440"/>',
     f'<asset id="a1" name="PS5 2026-11-18 23-59-15" start="0s" duration="{rt(src_dur)}" hasVideo="1" hasAudio="1" format="r1" audioSources="1" audioChannels="2" audioRate="48000"><media-rep kind="original-media" src="{escape(uri(SRC))}"/></asset>',
     f'<asset id="a2" name="outro" start="0s" duration="{rt(outro_dur)}" hasVideo="1" hasAudio="1" format="r1" audioSources="1" audioChannels="2" audioRate="48000"><media-rep kind="original-media" src="{escape(uri(T + chr(92) + "outro.mp4"))}"/></asset>']
for i, n in enumerate(['sting', 'title', 'thanks']):
    x.append(f'<asset id="g{i}" name="{n}" start="0s" duration="{rt(fr(3.5))}" hasVideo="1" format="r1"><media-rep kind="original-media" src="{escape(uri(T + chr(92) + "alpha" + chr(92) + n + ".mov"))}"/></asset>')
total = sum(b - a for _, a, b, _ in clips)
x += ['</resources>', '<library><event name="GTA 6 Ep 1"><project name="GTA6_EP1">',
      f'<sequence format="r1" duration="{rt(total)}" tcStart="0s" tcFormat="NDF" audioLayout="stereo" audioRate="48k"><spine>']
FX = [(x['start'] + e['f0'], ('lower-third: ' + e['text']) if e['type'] == 'lt' else f"punch-in {e['z']:.2f}x, {(e['f1'] - e['f0']) / FPS:.1f} s: {e['note']}") for x in json.load(open('fx.json')) for w in x['windows'] for e in w['fx']]
off = 0; edl = ['TITLE: GTA6_EP1', 'FCM: NON-DROP FRAME', '']
def tc(f): return f"{f // (3600*FPS):02d}:{f // (60*FPS) % 60:02d}:{f // FPS % 60:02d}:{f % FPS:02d}"
for n, (s, a, b, note) in enumerate(clips, 1):
    ref = 'a1' if s == 'src' else 'a2'
    inner = ''
    if note.startswith('intro'):
        inner = (f'<asset-clip ref="g0" lane="1" offset="{rt(a)}" start="0s" duration="{rt(fr(2.9))}" name="sting"/>'
                 f'<asset-clip ref="g1" lane="1" offset="{rt(a + fr(2.9))}" start="0s" duration="{rt(fr(3.5))}" name="title"/>')
    elif note.startswith('thanks'):
        inner = f'<asset-clip ref="g2" lane="1" offset="{rt(a)}" start="0s" duration="{rt(b - a)}" name="thanks"/>'
    for f, text in FX:                                     # punch-ins and lower-thirds: markers only, the picture is in the final render
        if off <= f < off + b - a: inner += f'<marker start="{rt(a + f - off)}" duration="1/{FPS}s" value="{escape(text, {chr(34): "&quot;"})}"/>'
    if note: inner += f'<marker start="{rt(a)}" duration="1/{FPS}s" value="{escape(note, {chr(34): "&quot;"})}"/>'
    x.append(f'<asset-clip ref="{ref}" offset="{rt(off)}" start="{rt(a)}" duration="{rt(b - a)}" name="{"src" if s == "src" else "outro"} {n:03d}" tcFormat="NDF">{inner}</asset-clip>')
    reel = 'PS5REC' if s == 'src' else 'OUTRO'
    edl.append(f"{n:03d}  {reel:<8} AA/V  C        {tc(a)} {tc(b)} {tc(off)} {tc(off + b - a)}")
    edl.append(f"* FROM CLIP NAME: {'PS5 2026-11-18 23-59-15.mp4' if s == 'src' else 'outro.mp4'}")
    if note: edl.append(f"* COMMENT: {note}")
    edl.append('')
    off += b - a
x += ['</spine></sequence></project></event></library>', '</fcpxml>']
open(os.path.join(OUT, 'GTA6_EP1_timeline.fcpxml'), 'w', encoding='utf-8').write('\n'.join(x))
open(os.path.join(OUT, 'GTA6_EP1_timeline.edl'), 'w', encoding='ascii').write('\n'.join(edl))
exp = sum(round(p['dur'] * FPS) for p in P)
print(len(clips), 'clips', total, 'frames; final has', exp)
assert sum('<marker' in l for l in x) and sum(l.count('punch-in') + l.count('lower-third') for l in x) == len(FX), 'a marker is missing'
assert abs(total - exp) <= 1, 'timeline length differs from the final render'
