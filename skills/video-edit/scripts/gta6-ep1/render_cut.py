import json
from render_episode import one
for p in json.load(open('pieces.json')):
    if p['id'] in ('028_src','028b_src'): print(one(p) or 'ok', flush=True)
print('CUT_DONE')
