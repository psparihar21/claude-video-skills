"""All menu-type screens in KEPT footage, 2 fps. Classes: flat colour (purple help/stats screens, grey loading), blurred backdrop
(pause / weapon wheel), map legend. Prints windows and writes scan/menu_windows.json for a by-eye check."""
import json, numpy as np
keep=json.load(open('plan.json'))['keep']
C=np.memmap('rgb2fps.raw',np.uint8,'r').reshape(-1,45,80,3); G=np.memmap('gray2fps.raw',np.uint8,'r').reshape(-1,180,320)
n=min(len(C),len(G)); sp,sm,_=np.load('vis_scores.npy')
kept=np.zeros(n,bool)
for a,b in keep: kept[int(a*2):int(np.ceil(b*2))]=True
flat=np.zeros(n); mode=np.zeros((n,3)); blur=np.zeros(n); dark=np.zeros(n)
for i in range(n):
    if not kept[i]: continue
    f=C[i].reshape(-1,3).astype(np.int16)
    # dominant colour: quantise to 16 levels
    q=(f//16); key=q[:,0]*256+q[:,1]*16+q[:,2]; u,c=np.unique(key,return_counts=True); k=u[c.argmax()]
    col=np.array([k//256,(k//16)%16,k%16])*16+8; d=np.abs(f-col).max(1); flat[i]=(d<14).mean(); mode[i]=col; dark[i]=f.mean()
    g=G[i].astype(np.float32); lap=np.abs(4*g[1:-1,1:-1]-g[:-2,1:-1]-g[2:,1:-1]-g[1:-1,:-2]-g[1:-1,2:])
    m=np.zeros_like(lap,bool); m[:,:70]=m[:,250:]=True; blur[i]=lap[m].mean()/(g.std()+6)      # sharpness of the left/right thirds
np.savez('menu_feats.npz',flat=flat,mode=mode,blur=blur,dark=dark)
def runs(mask,ml=1.0,gap=1.5):
    r=[];i=0
    while i<n:
        if mask[i]:
            j=i
            while j<n and mask[j]: j+=1
            r.append([i/2,j/2]); i=j
        else: i+=1
    m=[]
    for a,b in r:
        if m and a-m[-1][1]<=gap: m[-1][1]=b
        else: m.append([a,b])
    return [x for x in m if x[1]-x[0]>=ml]
purple=(flat>0.35)&(mode[:,0]>70)&(mode[:,2]>70)&(mode[:,1]<mode[:,0]-20)&(mode[:,1]<mode[:,2]-20)&kept
grey=(flat>0.9)&(np.ptp(mode,axis=1)<24)&(dark>12)&kept
blr=(blur<np.nanpercentile(blur[kept],6))&kept&(dark>10)
pause=(sp>0.55)&kept
R={'purple':runs(purple),'grey':runs(grey),'blur':runs(blr,1.5),'pause':runs(pause)}
json.dump(R,open('scan/menu_windows.json','w'))
f=lambda x:f"{int(x//3600)}:{int(x%3600//60):02d}:{x%60:04.1f}"
for k,v in R.items():
    print(k,len(v),'windows',round(sum(b-a for a,b in v),1),'s'); print('   ',' '.join(f"{f(a)}+{b-a:.1f}" for a,b in v))
