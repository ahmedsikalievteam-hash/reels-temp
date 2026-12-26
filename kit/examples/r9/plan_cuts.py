import json,numpy as np
env=np.load('env.npy'); fl=np.percentile(env,10); TH=fl+7
sm=np.convolve(env,np.ones(3)/3,'same'); N=len(env)
W=json.load(open('g_raw.json'))
def wi(t): return min(range(len(W)),key=lambda i:abs(W[i]['s']-t))
def cut_end(j):  # хвост слова дозвучивает до пола шума
    k=int(W[j]['e']*100)
    while k<N-1 and sm[k]>=fl+4: k+=1
    q=k
    while q<N-1 and q-k<8 and env[q]<TH: q+=1   # до 80 мс тишины запаса, но не в следующий звук
    return round(max(k,q-2)/100,2)
def cut_start(i):
    k=int((W[i]['s']-0.1)*100)
    while k<N-1 and sm[k]<fl+20: k+=1        # первый сильный голос слова
    while k>0 and sm[k]>=fl+4: k-=1          # назад до тишины (начало звука, вкл. «в», «ч»)
    q=k
    while q>0 and k-q<5 and env[q]<TH: q-=1
    return round(min(k,q+2)/100,2)
R=[(0.44,1.92),(5.72,11.91),(15.83,24.82),(26.41,39.17),(41.37,49.36),(52.88,53.47),(58.31,90.48),(92.40,115.52),(118.76,126.64),(131.91,134.67),(138.39,141.02)]
KEEP=[[cut_start(wi(a)),cut_end(wi(b))] for a,b in R]
print(KEEP)
segs=[]
for A,B in KEEP:
    c=A; s0=None
    for k in range(int(A*100)+5,int(B*100)-5):
        v=env[k]>TH
        if not v and s0 is None: s0=k
        if v and s0 is not None:
            if (k-s0)>=55: segs.append([c,round(s0/100+0.22,2)]); c=round(k/100-0.15,2)
            s0=None
    segs.append([c,B])
print(segs); print("итог",round(sum(b-a for a,b in segs),2))
json.dump({"keep":KEEP,"segs":segs},open('cuts.json','w'))
