"""shorts_metadata.md straight from make_shorts4.SHORTS + checks_shorts.json, so the file can never disagree with what was rendered."""
import json, sys
sys.path.insert(0,'scripts'); import make_shorts4 as M
C=json.load(open('checks_shorts.json')); TAG={1:'#GTA6 #GTAVI #PS5',2:'#GTA6 #GTAVI #Lucia',3:'#GTA6 #GTAVI #Gaming',4:'#GTA6 #GTAVI #PS5',5:'#GTA6 #GTAVI #Gaming',6:'#GTA6 #GTAVI #GTA6Gameplay',7:'#GTA6 #GTAVI #PS5'}
f=lambda x:f"{int(x//3600)}:{int(x%3600//60):02d}:{x%60:04.1f}"
L=['# GTA 6 - Episode 1 - Shorts','','Source = `PS5 2026-11-18 23-59-15.mp4`. All 1080x1920, 30 fps (source fps), HEVC + AAC 320k. Generated from the build script, so the timestamps are the rendered ones.','',
'| File | Length | Title | Hashtags | Captions | Loudness | True peak | Source timestamps |','|---|---|---|---|---|---|---|---|']
for S in M.SHORTS:
    n=f"Short_{S['n']:02d}.mp4"; c=C.get(n,{}); d=sum(x['b']-x['a'] for x in S['clips'])
    assert len(S['title'])<=60,S['title']; assert TAG[S['n']].split()[0]=='#GTA6' and len(TAG[S['n']].split())==3
    cap={'user':'your voice, Hinglish','game':'in-game dialogue, English',None:"none added (hook title + the game's own subtitles)"}[S['cap']]
    ts=' · '.join((f"{f(x['a'])}-{f(x['b'])}"+(f" (picture; your line {f(x['vo'])})" if x['vo'] is not None else '')) for x in S['clips'])
    L.append(f"| {n} | {d:.0f} s | {S['title']} | {TAG[S['n']]} | {cap} | {c.get('I','?')} LUFS | {c.get('peak','?')} dB | {ts} |")
open(r'%USERPROFILE%\Videos\pipeline\GTA6-Ep1\shorts\shorts_metadata.md','w',encoding='utf-8').write('\n'.join(L)+'\n'); print('metadata written')
