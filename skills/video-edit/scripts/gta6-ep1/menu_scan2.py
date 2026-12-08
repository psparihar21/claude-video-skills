"""Strict menu detector: every sample (2 fps) of KEPT footage is compared with exemplars of each GTA VI menu, no minimum length.
Writes scan/cand.json (candidate windows, padded) for a by-eye check."""
import json, numpy as np
keep=json.load(open('plan.json'))['keep']
G=np.memmap('gray2fps.raw',np.uint8,'r').reshape(-1,180,320); C=np.memmap('rgb2fps.raw',np.uint8,'r').reshape(-1,45,80,3)
n=min(len(G),len(C)); kept=np.zeros(n,bool)
for a,b in keep: kept[int(a*2):int(np.ceil(b*2))]=True
def ncc(blk,tpl):
    a=blk.reshape(len(blk),-1).astype(np.float32); a-=a.mean(1,keepdims=True); a/=a.std(1,keepdims=True)+1e-6
    b=tpl.reshape(-1).astype(np.float32); b=(b-b.mean())/(b.std()+1e-6); return a@b/len(b)
REG={'pause_left':((slice(0,110),slice(0,90)),[1350,5851,3180]),            # VI logo + Map / Game / Store list
     'top_tabs':((slice(0,14),slice(60,260)),[7060,5880,3336]),             # JASON & LUCIA | MAP | BRIEF | PROGRESS row
     'legend':((slice(95,180),slice(250,320)),[6604.7,5880,6360,6780,7080]), # bottom-right button list
     'wheel':((slice(0,30),slice(110,210)),[2608,5616.5,6496])}              # weapon / item wheel header
S={}
for k,((ry,rx),ts) in REG.items():
    tp=[np.array(G[int(t*2)][ry,rx]) for t in ts]; sc=np.zeros(n)
    for i in range(0,n,2000):
        blk=np.asarray(G[i:i+2000])[:,ry,rx]; sc[i:i+2000]=np.max([ncc(blk,t) for t in tp],0)
    S[k]=sc
m=np.load('menu_feats.npz'); mode=m['mode']; flat=m['flat']
pur=(flat>0.18)&(mode[:,0]>60)&(mode[:,2]>60)&(mode[:,1]<mode[:,0]-18)&(mode[:,1]<mode[:,2]-18)&(np.abs(mode[:,0]-mode[:,2])<40)
TH={'pause_left':0.5,'top_tabs':0.55,'legend':0.55,'wheel':0.6}
flag={k:(S[k]>t)&kept for k,t in TH.items()}; flag['purple']=pur&kept
any_=np.zeros(n,bool)
for k in flag: any_|=flag[k]; print(k,int(flag[k].sum()),'samples')
w=[];i=0
while i<n:
    if any_[i]:
        j=i
        while j<n and any_[j]: j+=1
        ks=[k for k in flag if flag[k][i:j].any()]
        if w and i/2-w[-1][1]<=2: w[-1][1]=j/2; w[-1][2]=sorted(set(w[-1][2]+ks))
        else: w.append([i/2,j/2,ks])
        i=j
    else: i+=1
json.dump(w,open('scan/cand.json','w'))
f=lambda x:f"{int(x//3600)}:{int(x%3600//60):02d}:{x%60:04.1f}"
print(len(w),'candidate windows',round(sum(b-a for a,b,_ in w),1),'s')
for a,b,k in w: print(f(a),f(b),round(b-a,1),k)
