import json, numpy as np
D=7818.87
ev=json.load(open('visual_events.json')); fr=json.load(open('freezes.json'))
segs=json.load(open('tr/segments.json',encoding='utf-8'))
gdb=np.load('game_db100ms.npy')
speech=[[s['start']-0.4,s['end']+0.4] for s in segs]
def merge(r):
    r=sorted(r); m=[]
    for a,b in r:
        if m and a<=m[-1][1]: m[-1][1]=max(m[-1][1],b)
        else: m.append([a,b])
    return m
speech=merge(speech)
cuts={}  # category -> list
def add(cat,a,b): cuts.setdefault(cat,[]).append([max(0,a),min(D,b)])
add('boot menus / settings',56.5,165.0)
add('boot menus / settings',175.0,186.5)
for a,b in ev['pause']: add('pause menu',a-0.9,b+0.9)   # +-0.9 s swallows the ~0.7 s blur fade on each side
for a,b in ev['map']: add('map screen',a-0.6,b+0.6)
for a,b in json.load(open('map2.json'))+json.load(open('map3.json')): add('map screen',a-0.3,b+0.3)   # other map layouts, found in the frame check
for a,b in fr:
    if a>60: add('idle / frozen frame',a+0.4,b-0.4)
for a,b in ev['black']:
    i,j=int(a*10),int(b*10)
    if gdb[i:j].mean()<-50 and b-a>=1.0: add('loading / black',a,b)
for a,b,k in json.load(open('menu_exact.json')): add(k,a,b)   # boundaries read off frames (menu scan, 2026-11-24)
add('quit to main menu',7773.0,D)
# subtract speech from every cut
def sub(r,holes,minlen=2.0):
    out=[]
    for a,b in r:
        cur=[[a,b]]
        for x,y in holes:
            nxt=[]
            for p,q in cur:
                if y<=p or x>=q: nxt.append([p,q])
                else:
                    if x>p: nxt.append([p,x])
                    if y<q: nxt.append([y,q])
            cur=nxt
        out+= [c for c in cur if c[1]-c[0]>=minlen]   # PAUSE_THRESHOLD 2 s (map screens: 1 s)
    return out
final={k:sub(merge(v),speech,1.0 if k=='map screen' else (0.2 if k in ('weapon / item wheel','menu screen','shop menu') else 2.0)) for k,v in cuts.items()}
# remove overlaps between categories (first wins)
allc=[];tot={}
for k,v in final.items():
    for a,b in v:
        allc.append([a,b,k])
allc.sort(); m=[]
for a,b,k in allc:
    if m and a<m[-1][1]:
        if b>m[-1][1]: m.append([m[-1][1],b,k])
    else: m.append([a,b,k])
m=[x for x in m if x[1]-x[0]>=0.5]
# a gameplay sliver shorter than 1.6 s between two cuts reads as a flash: swallow it, unless he speaks in it
n=[]
for x in m:
    if n and 0<x[0]-n[-1][1]<1.6 and not any(a<x[0] and b>n[-1][1] for a,b in speech): x=[n[-1][1],x[1],x[2]]
    n.append(x)
m=n
for a,b,k in m: tot[k]=tot.get(k,0)+b-a
keep=[];t=0
for a,b,k in m:
    if a>t: keep.append([round(t,2),round(a,2)])
    t=max(t,b)
if t<D: keep.append([round(t,2),D])
json.dump({'cuts':m,'keep':keep,'speech':speech},open('plan.json','w'))
f=lambda x:f"{int(x//3600)}:{int(x%3600//60):02d}:{int(x%60):02d}"
print({k:round(v/60,2) for k,v in tot.items()}, 'total cut min', round(sum(tot.values())/60,2))
print('kept', round(sum(b-a for a,b in keep)/60,2),'min in',len(keep),'segments')
# paused-but-talking windows (static frame while speaking -> needs B-roll/zoom)
for a,b in speech:
    for x,y in ev['pause']:
        o=min(b,y)-max(a,x)
        if o>0: print('talk over pause',f(max(a,x)),f(min(b,y)),round(o,1))
def src2out(t):
    o=0
    for a,b in keep:
        if t>=b: o+=b-a
        elif t>=a: return o+t-a
    return o
json.dump([[a,b] for a,b in keep],open('keep.json','w'))
import pickle; pickle.dump(keep,open('keep.pkl','wb'))
for t in [0,186,540,570,1200,1530,1890,2160,2430,3000,3360,3600,3960,4080,4500,5040,5640,6000,6300,6600,7200,7560]:
    print('src',f(t),'-> ep',f(src2out(t)))
