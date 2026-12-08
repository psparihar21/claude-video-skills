"""sheet.py START DUR [FPS] [name] -> frames/<name>.jpg, labelled contact sheet of the 4K final (6 columns)."""
import subprocess, sys, math, os
W = r"%USERPROFILE%\Videos\pipeline\GTA6-Myths\work-shorts"; SRC = r"%USERPROFILE%\Videos\pipeline\GTA6-Myths\UPLOAD\GTA6-Myths-final-4K.mp4"
a, d = float(sys.argv[1]), float(sys.argv[2]); fps = float(sys.argv[3]) if len(sys.argv) > 3 else 1
name = sys.argv[4] if len(sys.argv) > 4 else f"s{int(a)}"; rows = math.ceil(d * fps / 6)
os.chdir(W + r"\scripts")
vf = f"fps={fps},scale=400:-1,drawtext=fontfile=arial.ttf:text='%{{pts\:flt\:{a}}}':fontsize=26:fontcolor=yellow:box=1:boxcolor=black,tile=6x{rows}"
subprocess.run(["ffmpeg", "-nostdin", "-loglevel", "error", "-y", "-hwaccel", "cuda", "-ss", str(a), "-t", str(d), "-i", SRC, "-vf", vf, "-frames:v", "1", rf"{W}\frames\{name}.jpg"], check=True)
print(rf"{W}\frames\{name}.jpg")
