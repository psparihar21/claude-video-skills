"""python edge.py A B ... -> words with times + mic energy strip (0.1 s per char: ' ' <-60 dB, . <-45, o <-30, O louder) for each window"""
import json, sys, numpy as np
W = json.load(open('transcript/words.json', encoding='utf-8')); db = np.load('transcript/mic_db20ms.npy').astype(np.float32)
for arg in sys.argv[1:]:
    a, b = map(float, arg.split('-'))
    print(f'== {a}-{b}')
    print('  ' + ' '.join(f"{w['text']}@{w['start']:.2f}-{w['end']:.2f}" for w in W if a <= w['start'] < b))
    s = ''
    for t in np.arange(a, b, 0.1):
        v = db[int(t / 0.02):int(t / 0.02) + 5].max(); s += ' ' if v < -60 else '.' if v < -45 else 'o' if v < -30 else 'O'
    for i in range(0, len(s), 50): print(f'  {a + i * 0.1:8.1f} |{s[i:i + 50]}|')
