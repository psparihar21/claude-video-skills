import csv, json, numpy as np, sys
r = list(csv.DictReader(open(sys.argv[1])))
t = np.array([float(x['t']) for x in r]); m = np.array([float(x['Music']) for x in r]); sg=np.array([float(x['Singing']) for x in r])
ms = np.convolve(m, np.ones(5)/5, 'same'); on = ms > float(sys.argv[3]) if len(sys.argv)>3 else ms>0.35
segs=[]; i=0
while i<len(on):
    if on[i]:
        j=i
        while j<len(on) and on[j]: j+=1
        segs.append([float(t[i]),float(t[j-1]),float(m[i:j].mean()),float(sg[i:j].max())]); i=j
    else: i+=1
mg=[]
for s in segs:
    if mg and s[0]-mg[-1][1]<6: a=mg[-1]; mg[-1]=[a[0],s[1],max(a[2],s[2]),max(a[3],s[3])]
    else: mg.append(s)
mg=[[round(a-2,1),round(b+2,1),round(c,2),round(d,2)] for a,b,c,d in mg if b-a>=4]
json.dump(mg, open(sys.argv[2],'w')); print(len(mg))
