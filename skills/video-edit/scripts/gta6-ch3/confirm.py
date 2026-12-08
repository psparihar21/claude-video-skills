import json
M = json.load(open('menu_cand2.json'))
keep = [3,12,33,34,41,42,45,46,49,53,54,58,63,65,68,71,73,74,75,77,78,79,81,82,83,84,85,87,88,89,90,91,94,95,96,97,101,102,103,104,109,110,119,126,127,132,136,137,138,139,140,143,144,147,148,151,152,153,154,156,158,159,165,168]
wheel = [43,51,76,98,99,105,107,141,142,145,146,149,150,157,161,162,164]
C = [M[i] for i in keep + wheel]
for c in C:
    if c[3] == 'flat+map' or c[3] == 'map+flat': c[3] = 'map'
    if 'pause' in c[3] and 'flat' in c[3] and 'map' not in c[3]: c[3] = 'pause'
    if c[3] in ('flat+map+pause', 'map+pause', 'pause+map'): c[3] = 'map+pause'
    if c[3] == 'wheel+pause': c[3] = 'wheel'
C = [c for c in C if not (c[0] == 0 and c[1] < 1620)]
C.sort(); json.dump(C, open('confirmed.json', 'w')); print(len(C), 'confirmed spans')
