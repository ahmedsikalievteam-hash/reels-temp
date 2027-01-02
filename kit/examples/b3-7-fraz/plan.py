import json,subprocess,numpy as np
A=np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i","src.mp4","-ac","1","-ar","16000","-f","s16le","-"],capture_output=True).stdout,np.int16).astype(np.float32)/32768
n=len(A)//160; env=20*np.log10(np.sqrt((A[:n*160].reshape(n,160)**2).mean(1))+1e-9); np.save("env.npy",env)
FL=float(np.percentile(env,10)); N=n; sm=np.convolve(env,np.ones(3)/3,'same')
print("floor",round(FL,1),"p50",round(float(np.median(env)),1))
W=json.load(open('words.json')); E=json.load(open('e2e.json'))
# (старт первого слова, старт последнего слова) — последние чистые дубли
R=[(0.36,6.36),(7.24,17.0),(21.84,35.02),(38.30,42.10),(49.53,52.72),(53.56,58.63),(64.67,67.94),(68.94,71.97),(76.81,83.44),(84.72,94.32),(97.80,109.77),(113.49,119.30),(123.18,134.48)]
words=[dict(w,r=ri) for ri,(a,b) in enumerate(R) for w in W if a-0.03<=w['s']<=b+0.03]
if __name__=="__main__":
    for ri in range(len(R)): print(ri," ".join(w['w'] for w in words if w['r']==ri))
def punct(w):
    c=[e for e in E if abs(e['s']-w['s'])<0.45 and e['w'].lower().strip(',.?!«»—:…"')==w['w']]
    x=c[0]['w'] if c else ''
    return x[-1] if x and x[-1] in ',.?!:;—»…' else ''
TH=FL+14
def ac_end(w,lim):
    k=int(w['e']*100); end=k
    for q in range(max(k-5,0),min(int(lim*100),k+45,N)):
        if sm[q]>TH: end=q+1
        elif q-end>7: break
    return end/100
def ac_on(w,lim):
    k=int(w['s']*100); st=k
    if sm[min(k+3,N-1)]<TH:
        q=k
        while q<min(k+25,N-1) and sm[q]<=TH: q+=1
        return q/100
    for q in range(k+5,max(int(lim*100),k-25,0),-1):
        if sm[q]>TH: st=q
        elif st-q>5: break
    return st/100
segs=[]; c=max(0,ac_on(words[0],0)-0.12); log=[]
for p,nx in zip(words,words[1:]):
    cont=p['r']==nx['r']; pu=punct(p)
    tgt=0.32 if pu and pu in '.?!…»' else (0.24 if pu and pu in ',:—;' else 0.17)
    if not cont:
        ni=[w for w in W if w['s']>p['e']-0.01 and w['s']>p['s']][0]; pv=[w for w in W if w['s']<nx['s']-0.01][-1]
        pe=ac_end(p,ni['s']-0.02); on_n=ac_on(ni,pe); ns=ac_on(nx,pv['e']); en_p=ac_end(pv,ns-0.02)
        tgt=max(tgt,0.30); ea=min(pe+tgt*0.55,on_n-0.04); sb=max(ns-(tgt-(ea-pe)),en_p+0.04); sb=min(sb,ns-0.03)
        segs.append([c,ea]); c=sb; log.append((round(p['e'],2),p['w'],'|',nx['w'],'ДУБЛЬ пауза',round(ea-pe+ns-sb,2),'end',pe,'on',ns)); continue
    pe=ac_end(p,nx['s']); ns=ac_on(nx,pe); g=ns-pe
    if g-tgt>=0.25:   # склейка только ради заметного выигрыша
        a=max(0.12,tgt*0.55); b=max(0.08,tgt-a); segs.append([c,pe+a]); c=ns-b; log.append((round(pe,2),p['w'],'|',nx['w'],round(g,2),'→',round(a+b,2)))
segs.append([c,min(ac_end(words[-1],135.2)+0.3,135.1)])
# сетка кадров
K=[]
for a,b in segs:
    f0=int(np.floor(a*30+1e-6)); f1=int(np.ceil(b*30-1e-6)); K.append([f0,f1])
for x,y in zip(K,K[1:]): 
    if y[0]<x[1]: print("!! overlap",x,y)
if __name__=="__main__":
    tb=ac_on([w for w in words if abs(w['s']-97.803)<0.02][0],97.7); print("а on",tb)
    for i,(f0,f1) in enumerate(K):
        if f0<=97.9*30<f1: K[i][0]=int(round((97.79-0.27)*30))
    for i in range(len(K)-1):   # «вот | на вот этом»: начать точно с «на»
        if 3390<K[i+1][0]<3410: K[i+1][0]=3405; K[i][1]=3311
    json.dump([[0,0],[97.40,97.785]],open("mute.json","w"))
    for l in log: print(*l)
    print("итог",round(sum(b-a for a,b in K)/30,2),"кусков",len(K)); json.dump({"frames":K},open("cuts.json","w"))
