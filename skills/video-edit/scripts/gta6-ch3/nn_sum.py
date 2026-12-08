import json, collections
for k in range(5):
    try: L = [json.loads(l) for l in open(f'nn_{k}.jsonl')]
    except Exception: continue
    c = collections.Counter(); hi = collections.defaultdict(list)
    for t, r in L:
        for cls, s, box in r:
            c[cls] += 1
            if 'EXPOSED' in cls and cls not in ('FEET_EXPOSED', 'ARMPITS_EXPOSED', 'BELLY_EXPOSED', 'MALE_BREAST_EXPOSED', 'FACE_FEMALE', 'FACE_MALE') and s > 0.4: hi[cls].append(t)
    print('file', k, len(L), 'frames with hits'); print('  ', dict(c.most_common(14)))
    for cls, ts in hi.items(): print('   ', cls, len(ts), [round(x) for x in ts[:40]])
