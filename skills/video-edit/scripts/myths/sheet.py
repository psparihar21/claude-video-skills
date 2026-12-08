"""contact sheet of the source: python sheet.py START END [STEP] -> sheets/r5/<start>.jpg, 6 columns, src seconds burned in"""
import subprocess, sys, math
SRC = r"%USERPROFILE%\Videos\PS5 Recordings\PS5 2026-11-30 22-52-21.mp4"
a, b = float(sys.argv[1]), float(sys.argv[2]); st = float(sys.argv[3]) if len(sys.argv) > 3 else 1.0
n = int((b - a) / st); rows = math.ceil(n / 6)
vf = (f"fps=1/{st},scale=320:-2,drawtext=fontfile='C\:/Windows/Fonts/arialbd.ttf':text='%{{eif\:t+{a}\:d}}.%{{eif\:mod((t+{a})*10\,10)\:d}}':"
      rf"x=4:y=4:fontsize=26:fontcolor=yellow:box=1:boxcolor=black@0.6,tile=6x{rows}")
out = f'sheets/r5/{int(a)}_{int(b)}.jpg'
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-c:v', 'libdav1d', '-ss', str(a), '-t', str(b - a), '-i', SRC, '-vf', vf, '-frames:v', '1', '-q:v', '4', out], check=True)
print(out)
