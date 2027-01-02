import json,numpy as np
env=np.load('env.npy');FL=float(np.percentile(env,10));N=len(env);sm=np.convolve(env,np.ones(3)/3,'same')
W=json.load(open('words.json'));E=json.load(open('words_e2e.json'))
R=[(0.6,8.07),(8.6,15.4),(22.4,25.0),(25.7,32.4),(33.05,62.3),(67.2,70.5),(70.7,74.4),(77.25,77.9),(78.90,112.6)]
words=[dict(w,r=i) for i,(a,b) in enumerate(R) for w in W if a<=w['s']+.02 and w['s']<b]
def punct(w):
    c=[e['w'] for e in E if abs(e['s']-w['s'])<.45 and e['w'].lower().strip(',.?!«»—:…-').replace('ё','е')[:3]==w['w'][:3]]
    return c[0][-1] if c and c[0][-1] in ',.?!:;—…' else ''
TH=FL+20
def ac_end(w,lim):
    k=int(w['e']*100);end=k
    for q in range(k-5,min(int(lim*100),k+40,N)):
        if sm[q]>TH:end=q+1
    return end/100
def ac_on(w,lim):
    k=int(w['s']*100);st=k
    for q in range(k+5,max(int(lim*100),k-25,0),-1):
        if sm[q]>TH:st=q
    return st/100
fr=lambda t:round(round(t*30)/30,4)
segs=[];c=fr(ac_on(words[0],0)-.10)
for p,n in zip(words,words[1:]):
    pu=punct(p);tgt=.36 if pu in ('.','?','!','…') and pu else (.26 if pu else .18)
    nx=[w for w in W if w['s']>p['e']-.001 and w['s']>p['s']][0]; pv=[w for w in W if w['s']<n['s']-.001][-1]
    if p['r']!=n['r']:
        tgt=max(tgt,.30);pe=ac_end(p,nx['s']-.03);ns=ac_on(n,pv['e']+.03)
    else: pe=ac_end(p,n['s']);ns=ac_on(n,pe)
    if p['r']!=n['r'] or (ns-pe)-tgt>=.25:
        a=fr(pe+tgt*.55);b=fr(ns-tgt*.45)
        if p['r']!=n['r']:
            a=fr(min(a,ac_on(nx,pe)-.04));b=fr(max(b,ac_end(pv,ns)+.03))
        segs.append([c,a]);print(f"{p['w']}|{n['w']} пауза {ns-pe:.2f} → {a-pe+ns-b:.2f}  [{pe:.2f} {a:.2f} // {b:.2f} {ns:.2f}] {pu}{' СКЛЕЙКА' if p['r']!=n['r'] else ''}");c=b
segs.append([c,fr(ac_end(words[-1],112.6)+.30)])
segs[-1][1]=min(segs[-1][1],112.7667)
print('итог',round(sum(b-a for a,b in segs),2),len(segs));print(' '.join(w['w'] for w in words))
json.dump(segs,open('cuts.json','w'));json.dump(words,open('kept.json','w'),ensure_ascii=False)
