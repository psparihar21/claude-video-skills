import json
w = json.load(open('transcript/words.json', encoding='utf-8'))
with open('transcript/words_at.txt', 'w', encoding='utf-8') as f:
    for a, b in [(2362, 2382), (12986, 13000), (6405, 6418), (13910, 13916), (13856, 13862), (16149, 16160), (4429, 4436)]:
        f.write(f"{a} " + ' '.join(f"{x['text']}@{x['start']:.1f}" for x in w if a <= x['start'] < b) + "\n")
