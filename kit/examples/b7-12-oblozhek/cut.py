import json,numpy as np
e=np.load('env5.npy');TH=-44.5;V=e>TH
F=np.concatenate([np.load(f'_f{p}.npy') for p in(0,1,2)])
# куски речи (окна поиска голоса)
W=[(.4,3.6),(14.2,16.2),(21.2,22.5),(24.55,25.7),(29.72,32.6),(36.2,37.7),(39.3,40.7),(51.2,55.2),(60.3,62.5),(63.2,64.3),(66.5,68.3),(70.6,72.4),(74.7,76.2),(78.9,80.4),(82.95,85.2),(87.5,88.8),(89.2,90.4),(92.7,95.3),(107.25,111.75),(121.66,125.5),(128.05,131.9),(134.1,136.1),(138.33,139.95),(144.2,148.1)]
def runs(s,t,gap=.10):
    i,j=int(s*200),int(t*200);r=[];k=i
    while k<j:
        if V[k]:
            m=k
            while m<j and V[m:m+int(gap*200)].any():m+=1
            r.append([k/200,m/200]);k=m
        else:k+=1
    return [x for x in r if x[1]-x[0]>.03]
P=[]
for s,t in W:P+=[(a,b,q==0) for q,(a,b) in enumerate(runs(s,t))]
# стык: после голоса 0,045, перед голосом 0,035; номера кадров целые
K=[]
for a,b,first in P:K.append([int(np.floor((a-.03)*30)),int(np.ceil((b+.035)*30)),first])
K[0][0]=max(0,int((P[0][0]-.05)*30))
M=[K[0]]
for k in K[1:]:
    if k[0]<=M[-1][1]:M[-1][1]=k[1]
    else:M.append(k)
def sil(k):  # тишина слева/справа внутри кадров
    q=V[int(k[0]/30*200):int(k[1]/30*200)];return np.argmax(q)/200,np.argmax(q[::-1])/200
for x,y in zip(M,M[1:]):
    while sil(x)[1]+sil(y)[0]>.095:
        l,r=sil(x)[1],sil(y)[0]
        if l>=r and l>.055:x[1]-=1
        elif r>.05:y[0]+=1
        else:break
M[-1][1]+=3;J=[round(sil(x)[1]+sil(y)[0],2) for x,y in zip(M,M[1:])]
json.dump([k[:2] for k in M],open('cuts.json','w'));n=0;o=[]
for k in M:o.append((round(n/30,2),round(k[0]/30,2),round(k[1]/30,2)));n+=k[1]-k[0]
print('длина',round(n/30,2),'кусков',len(M));print(o);print('тишина на стыках',J)
print('лицо: верх кепки/волос',np.nanpercentile(F[:,8],[2,50,98]),'губа',np.nanpercentile(F[:,3],[2,50,98]),'x',np.nanpercentile(F[:,1],[2,50,98]),'пропуски',int(np.isnan(F[:,1]).sum()))
