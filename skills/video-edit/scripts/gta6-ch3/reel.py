"""reel.py OUT : review reel from the 720p previews: each segment labelled 'Part N  h:mm:ss' (top-left) so a note maps straight to the timeline."""
import subprocess, sys, os
SEG = [(1, 0, 50, 'cold open, sting, Chapter III'), (1, 2523, 2549, 'file 2>3 join inside the cutscene (13 s gap)'),
       (1, 4488, 4518, 'chapter card - street race'), (1, 5149, 5240, 'Jack of Hearts - blur'), (1, 9676, 9736.3, 'subscribe, end card, end screen'),
       (2, 0, 40, 'cold open, sting'), (2, 922, 947, 'chapter - Donovan Banks'), (2, 5300, 5325, 'file 4>5 join + chapter'), (2, 9252, 9301.9, 'subscribe, end card, end screen')]
out = sys.argv[1]; parts = []
for i, (P, a, b, note) in enumerate(SEG):
    f = f'logs/reel_{i}.mp4'; parts.append(f)
    lab = f"Part {P}  %{{eif\\:floor(({a}+t)/3600)\\:d}}\\:%{{eif\\:mod(floor(({a}+t)/60),60)\\:d\\:2}}\\:%{{eif\\:mod(floor({a}+t),60)\\:d\\:2}}  {note}"
    vf = f"drawtext=fontfile='C\\:/Windows/Fonts/arialbd.ttf':text='{lab}':fontsize=22:fontcolor=yellow:box=1:boxcolor=black@0.6:boxborderw=6:x=12:y=12"
    subprocess.run(['ffmpeg', '-hide_banner', '-v', 'error', '-y', '-ss', str(a), '-t', str(b - a), '-i', f'p{P}_preview.mp4', '-vf', vf,
                    '-c:v', 'h264_nvenc', '-cq', '24', '-preset', 'p5', '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', f], check=True)
with open('logs/reel.txt', 'w') as fh: fh.writelines(f"file '{os.path.basename(p)}'\n" for p in parts)
subprocess.run(['ffmpeg', '-hide_banner', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', 'logs/reel.txt', '-c', 'copy', '-movflags', '+faststart', out], check=True)
print(out)
