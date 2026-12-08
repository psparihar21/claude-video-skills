import json
T = json.load(open('timeline.json')); shapes = ['triangle', 'circle', 'cross', 'square']; jobs = []
for i, m in enumerate(m for m in T['marks'] if m['num'] not in (0, 100)):
    n = m['num']
    if n == 270: v = {'label': 'BONUS MYTH', 'num': '+1', 'name': 'Alligators in the rivers'}
    elif n == 99: v = {'label': 'SECRET MYTH', 'num': '??', 'name': 'Hidden fastest car'}
    else: v = {'label': 'MYTH', 'num': f'#{n:02d}', 'name': m['name']}
    v['shape'] = shapes[i % 4]; jobs.append(['myth_card', f'card_{n}', v])
for k in 'CBH': jobs.append(['verdict', f'verdict_{k}', {'verdict': k}])
for s in shapes: jobs.append(['transition', f'trans_{s}', {'shape': s}])
jobs.append(['intro_long', 'intro', {'note': 'GTA 6', 'tag': '38 myths tested', 'kind': 'gameplay'}])
jobs.append(['subscribe', 'subscribe', {}])
jobs.append(['outro_long', 'outro', {'next': 'UFO + Bigfoot video soon', 'right': 'Best video', 'goal': ''}])
json.dump(jobs, open('gfx/jobs.json', 'w'), indent=0); print(len(jobs), 'graphics')
