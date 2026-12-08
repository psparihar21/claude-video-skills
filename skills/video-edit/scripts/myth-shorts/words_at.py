import json, sys
import sys; sys.stdout.reconfigure(encoding="utf-8")
W = r"%USERPROFILE%\Videos\pipeline\GTA6-Myths\work-shorts"; ws = json.load(open(W + r"\transcript\words.json", encoding='utf-8'))
for spec in sys.argv[1:]:
    a, b = map(float, spec.split('-'))
    print(f"[{spec}] " + ' '.join(f"{w['text']}|{w['end']:.1f}" for w in ws if a <= w['start'] < b))
