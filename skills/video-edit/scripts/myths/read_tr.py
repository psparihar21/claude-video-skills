import json
s=json.load(open(r'transcript/segments.json',encoding='utf-8'))
with open('transcript/read.txt','w',encoding='utf-8') as f:
    for x in s: f.write(f"{x['start']:8.1f} {x['text']}\n")
print(len(s))
