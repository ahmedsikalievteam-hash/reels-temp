import json,numpy as np,subprocess,cv2
A=np.frombuffer(subprocess.run("ffmpeg -v error -i src.mp4 -ac 1 -ar 16000 -f s16le -".split(),capture_output=True).stdout,np.int16)/32768
n=len(A)//160;env=20*np.log10(np.sqrt((A[:n*160].reshape(n,160)**2).mean(1))+1e-9);N=n
FL=float(np.percentile(env,10));sm=np.convolve(env,np.ones(3)/3,'same');TH=FL+20
print("пол",round(FL),"порог",round(TH),"громкие",round(np.percentile(env,90)))
c=cv2.VideoCapture("src.mp4");F=[]
while True:
    ok,f=c.read()
    if not ok:break
    F.append(cv2.resize(cv2.cvtColor(f,6),(90,160)).astype(np.float32))
F=np.array(F);NF=len(F)
W=json.load(open('words.json'));E=json.load(open('words_e2e.json'))
R=[(0.2,64.6),(66.3,69.2),(71.75,94.9)]
words=[dict(w,r=i) for i,(a,b) in enumerate(R) for w in W if a<=w['s']+.02 and w['s']<b]
def punct(w):
    c=[e['w'] for e in E if abs(e['s']-w['s'])<.45 and e['w'].lower().strip(',.?!«»—:…-').replace('ё','е')[:3]==w['w'][:3]]
    return c[0][-1] if c and c[0][-1] in ',.?!:;—…' else ''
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
segs=[];c0=max(0,round((ac_on(words[0],0)-.10)*30))
for p,nx_ in zip(words,words[1:]):
    pu=punct(p);tgt=.36 if pu and pu in '.?!…' else (.26 if pu else .18);join=p['r']!=nx_['r']
    if join:
        tgt=max(tgt,.24);nn=[w for w in W if w['s']>p['s']][0];pv=[w for w in W if w['s']<nx_['s']-.001][-1]
        pe=ac_end(p,nn['s']-.03);ns=ac_on(nx_,pv['e']+.03);lo=pe;hi=ac_on(nn,pe)-.03;lo2=ac_end(pv,ns)+.03
    else:
        pe=ac_end(p,nx_['s']);ns=ac_on(nx_,pe)
        if ns-pe-tgt<.2:continue
        hi=ns;lo2=pe
    # все пары (a,b) с нужной паузой: выбираем самые похожие кадры
    best=None
    for a in range(round((pe+.07)*30),round(min(hi,pe+tgt-.05)*30)+1):
        for d in(-1,0,1):
            b=round((ns-(tgt-(a/30-pe)))*30)+d
            if b/30>ns-.05 or b/30<lo2 or b<=a:continue
            s=np.abs(F[a-1]-F[min(b,NF-1)]).mean()+abs(d)*.8
            if best is None or s<best[0]:best=(s,a,b)
    if best is None:a=round((pe+.08)*30);b=round((ns-.07)*30);best=(-1,a,b)
    s,a,b=best;segs.append([c0,a]);c0=b
    print(f"{p['w']}|{nx_['w']} {ns-pe:.2f}→{a/30-pe+ns-b/30:.2f} [{pe:.2f} {a/30:.2f}//{b/30:.2f} {ns:.2f}] разн {s:.1f}{' СКЛЕЙКА' if join else ''}")
segs.append([c0,min(NF,round((ac_end(words[-1],94.9)+.35)*30))])
print('итог',sum(b-a for a,b in segs)/30,len(segs));json.dump(segs,open('cuts.json','w'));json.dump(words,open('kept.json','w'),ensure_ascii=False)
