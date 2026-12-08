import json, sys
sys.path.insert(0, 'scripts')
w = json.load(open('transcript/words.json', encoding='utf-8'))
plan = json.load(open('plan_myths.json'))
spots = [254, 369, 546, 1166, 1199, 1213, 2470, 6710, 6720, 7478, 7729, 8770, 10841, 10998, 12499, 14480, 224]
with open('transcript/intro_dump.txt', 'w', encoding='utf-8') as f:
    for p in plan:
        a = p['keep'][0][0]
        f.write(f"#{p['num']} keep from {a}: " + ' '.join(f"{x['text']}@{x['start']:.2f}" for x in w if a - 3 <= x['start'] < a + 22) + "\n")
    f.write("\nSPOTS\n")
    for s in spots:
        f.write(f"{s}: " + ' '.join(f"{x['text']}@{x['start']:.2f}" for x in w if s - 2 <= x['start'] < s + 12) + "\n")
