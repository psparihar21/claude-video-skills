"""Turn the by-eye menu list (1 fps tiles) into exact source cut windows using 10 fps frame-difference peaks. -> menu_cuts.json"""
import json, subprocess, numpy as np
T=json.load(open('scan/sheet_times.json')); P=json.load(open('plan.json'))
# (sheet,row,first col,last col,label); whole menus, wheels >= 3 s, shop-sell menu. 1-2 s wheel flickers stay in.
F=[(2,18,22,23,'map'),(2,19,0,0,'map'),(3,3,23,23,'wheel'),(3,4,0,8,'wheel'),(3,11,2,4,'wheel'),(3,20,4,6,'wheel'),(3,21,12,14,'wheel'),
   (6,21,8,11,'wheel'),(7,8,18,22,'wheel'),(7,17,1,3,'wheel'),(8,17,8,14,'wheel'),(9,4,16,17,'pause'),(9,4,19,19,'pause'),(9,13,0,1,'pause'),
   (10,0,23,23,'map'),(10,1,0,3,'map'),(10,5,7,15,'wheel'),(10,6,0,5,'wheel'),(10,16,5,5,'loading'),(11,0,18,23,'shop'),(11,1,0,1,'shop'),
   (11,4,13,21,'stats'),(11,14,10,14,'wheel')]
EXTRA=[(3342.0,3345.0,'help/pause remnant')]
cells=[]
for s,r,c0,c1,l in F:
    for c in range(c0,c1+1): cells.append((T[s*528+r*24+c],l))
cells.sort(); G=[]
for x,l in cells:
    if G and x-G[-1][1]<=1.6: G[-1][1]=x
    else: G.append([x,x,l])
for a,b,l in EXTRA: G.append([a,b,l])
G.sort()
def frames(t0,t1):
    r=subprocess.run(['ffmpeg','-v','error','-ss',f'{t0:.2f}','-t',f'{t1-t0:.2f}','-i','proxy.mkv','-vf','fps=10,scale=160:90,format=gray','-f','rawvideo','-'],capture_output=True).stdout
    return np.frombuffer(r,np.uint8).reshape(-1,90,160).astype(np.float32)
out=[]
for a,b,l in G:
    t0=max(0,a-2.0); f=frames(t0,b+3.0); d=np.r_[0,np.abs(np.diff(f,axis=0)).mean((1,2))]
    tt=t0+np.arange(len(d))/10
    m=(tt>=a-1.2)&(tt<=a+0.15); sa=tt[m][d[m].argmax()] if m.any() and d[m].max()>1.2 else a-0.5
    m=(tt>=b+0.2)&(tt<=b+1.4); sb=tt[m][d[m].argmax()] if m.any() and d[m].max()>1.2 else b+1.0
    # only what is still kept; small safety of 0.1 s
    out.append([round(float(sa)-0.1,2),round(float(sb)+0.1,2),l])
json.dump(out,open('menu_cuts.json','w'))
f=lambda x:f"{int(x//3600)}:{int(x%3600//60):02d}:{x%60:05.2f}"
for a,b,l in out: print(f(a),f(b),f'{b-a:5.1f}s',l)
print('total',round(sum(b-a for a,b,_ in out),1),'s')
