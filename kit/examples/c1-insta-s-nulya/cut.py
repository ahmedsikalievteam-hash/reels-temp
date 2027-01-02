import json,numpy as np,wave
SR=48000;FPS=30
w=wave.open('s48.wav');a=np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(np.float32)/32768
W=json.load(open('words.json'))
def words(t0,t1):return [x for x in W if t0-.01<=x['s']<t1]
H1=[(1.0,4.3),(6.5,9.10),(10.0,15.8)]
H2=[(30.8,36.2),(41.0,44.85)]
B=[(46.85,50.7),(53.5,76.6),(78.8,82.0),(82.5,86.8),(87.6,89.6),(89.9,96.36),(98.2,107.9),(119.9,125.3)]
hop=240;n=len(a)//hop;e=20*np.log10(np.sqrt((a[:n*hop].reshape(n,hop)**2).mean(1))+1e-7);e=np.convolve(e,np.ones(3)/3,'same')
fl=np.percentile(e,10)
def voiced(t0,t1,th):  # участки голоса
    i0,i1=int(t0*200),int(t1*200);v=e[i0:i1]>th;r=[];s=None
    for i,x in enumerate(np.r_[v,False]):
        if x and s is None:s=i
        if not x and s is not None:
            r.append([i0+s,i0+i]);s=None
    m=[]
    for q in r:
        if m and q[0]-m[-1][1]<8:m[-1][1]=q[1]   # разрывы <40 мс — внутри слова
        else:m.append(q)
    return [[x/200,y/200] for x,y in m if y-x>=6]
def plan(S):
    out=[]
    for t0,t1 in S:
        ws=words(t0,t1);loud=np.percentile(e[int(t0*200):int(t1*200)],85);th=max(fl+9,loud-30)
        V=voiced(t0-.0,t1,th);
        # первый звук — не раньше первого слова-0.12; последний — не позже конца последнего слова+0.35
        V=[v for v in V if v[1]>ws[0]['s']-.05 and v[0]<ws[-1]['e']+.25]
        cur=[max(V[0][0],ws[0]['s']-.14),V[0][1]]
        for v in V[1:]:
            gap=v[0]-cur[1]
            if gap>.17:
                out.append(cur);cur=list(v)
            else:cur[1]=v[1]
        out.append(cur)
    return out,fl
for nme,S in(('H1',H1),('H2',H2),('B',B)):
    P,_=plan(S);print('\n##',nme,'пол',round(float(fl),1))
    for p,q in zip(P,P[1:]+[None]):
        ws=[x['w'] for x in W if p[0]-.15<=x['s']<p[1]-.02];print(f'{p[0]:.2f}-{p[1]:.2f}  пауза {q[0]-p[1]:.2f} ' if q else f'{p[0]:.2f}-{p[1]:.2f} ',' '.join(ws))
    json.dump(P,open(f'plan_{nme}.json','w'))
