import json
p='scripts/mic_bleed.py'; s=open(p).read(); s=s.replace("bad=[[a-0.5,b+0.5,m]","bad=[[a-0.5,b+2.2,m]"); open(p,'w').write(s)
E=json.load(open('menu_exact.json'))
for e in E:
    if 6771<=e[0]<=6772: e[0]=6770.8
json.dump(E,open('menu_exact.json','w'))
p='scripts/assemble_audio.py'; s=open(p).read(); i=s.index("ln = (f\"loudnorm")
s=s[:i]+'''base = (f"loudnorm=I=-13.8:TP=-1.5:LRA=11:measured_I={m['input_i']}:measured_TP={m['input_tp']}:measured_LRA={m['input_lra']}"
        f":measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true,aresample=192000,alimiter=limit=%.3f:attack=1:release=50:level=disabled,aresample=48000")
for lim in (0.70, 0.62, 0.55, 0.48, 0.42):   # AAC overshoots the limiter, so measure the ENCODED file and tighten until it passes
    subprocess.run(['ffmpeg', '-hide_banner', '-v', 'error', '-y', '-i', 'episode_lim.wav', '-af', base % lim, '-ar', '48000', '-c:a', 'aac', '-b:a', '320k', 'episode_audio.m4a'], check=True)
    o = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', 'episode_audio.m4a', '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr
    I = float(re.findall(r'I:\s+(-?[\d.]+) LUFS', o)[-1]); tp = float(re.findall(r'Peak:\s+(-?[\d.]+) dBFS', o)[-1])
    print('limit', lim, 'encoded', I, 'LUFS', tp, 'dBTP', flush=True)
    if tp <= -1.2: break
assert tp <= -1.0 and -15 <= I <= -13, (I, tp)
print('AUDIO_ASSEMBLED', I, tp, flush=True)
'''
open(p,'w').write(s)
