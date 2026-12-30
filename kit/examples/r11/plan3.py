import json,numpy as np,subprocess
a=np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i","raw.wav","-f","s16le","-"],capture_output=True).stdout,np.int16)/32768
n=len(a)//160;env=20*np.log10(np.sqrt((a[:n*160].reshape(n,160)**2).mean(1))+1e-6);np.save('env.npy',env)
# Нарезка v2: паузы ужимаются по месту (после точки длиннее, внутри фразы короче), края слов — по огибающей
import json,numpy as np
env=np.load('env.npy'); FL=float(np.percentile(env,10)); N=len(env)
sm=np.convolve(env,np.ones(3)/3,'same')
W=json.load(open('g_raw.json')); E=json.load(open('g_e2e.json'))
R=[(0.5,78.0)]
words=[dict(w,r=ri) for ri,(a,b) in enumerate(R) for w in W if w['s']>=a-0.02 and w['e']<=b+0.02]
def punct(w):
    c=[e for e in E if abs(e['s']-w['s'])<0.45 and e['w'].lower().strip(',.?!«»—:…')==w['w']]
    x=c[0]['w'] if c else ''
    return x[-1] if x and x[-1] in ',.?!:;—»…' else ''
TH=FL+20
def ac_end(w,lim):   # последний кадр голоса слова (с запасом на шипящие)
    k=int(w['e']*100); end=k
    for q in range(k-5,min(int(lim*100),k+40,N)):
        if sm[q]>TH: end=q+1
    return end/100
def ac_on(w,lim):
    k=int(w['s']*100); st=k
    for q in range(k+5,max(int(lim*100),k-25,0),-1):
        if sm[q]>TH: st=q
    return st/100
segs=[]; c=round(ac_on(words[0],words[0]["s"]-0.3)-0.10,2); log=[]
for i,(p,n) in enumerate(zip(words,words[1:])):
    contiguous=p['r']==n['r']
    pe=ac_end(p,n['s']); ns=ac_on(n,pe)
    pu=punct(p)
    tgt=0.34 if pu and pu in '.?!»…' else (0.24 if pu and pu in ',:—;' else 0.16)
    if not contiguous:  # склейка дублей: всегда режем, оставляя целевую паузу
        nxt=min([w['s'] for w in W if w['s']>p['e']+0.01]+[999]); prv=max([w['e'] for w in W if w['e']<n['s']-0.01]+[0])
        pe=ac_end(p,min(p['e']+0.4,nxt-0.03)); ns=ac_on(n,max(n['s']-0.3,prv+0.03))
        tgt=min(tgt,(nxt-0.03-pe)+(ns-prv-0.03)) if False else tgt
        ea=pe+min(0.12,tgt/2); sb=ns-(tgt-min(0.12,tgt/2))
        on_next=ac_on([w for w in W if w['s']>p['e']+0.01][0],pe) if nxt<999 else 999
        ea=min(ea,on_next-0.04,p['e']+0.25); end_prev=ac_end([w for w in W if w['e']<n['s']-0.01][-1],ns) if prv>0 else 0
        sb=max(sb,end_prev+0.04)
        segs.append([c,round(ea,2)]); c=round(max(sb,ns-0.10),2); log.append((round(p['e'],2),p['w'],n['w'],'дубль',tgt)); continue
    g=ns-pe
    if g-tgt>=0.08:
        pad_a=max(0.12,tgt*0.55); pad_b=max(0.07,tgt-pad_a)
        segs.append([c,round(pe+pad_a,2)]); c=round(ns-pad_b,2); log.append((round(pe,2),p['w'],n['w'],round(g,2),'→',round(pad_a+pad_b,2)))
segs.append([c,round(ac_end(words[-1],words[-1]['e']+0.5)+0.25,2)])
for l in log: print(l)
print('итог',round(sum(b-a for a,b in segs),2),'кусков',len(segs))
json.dump({"segs":segs},open('cuts.json','w'))
