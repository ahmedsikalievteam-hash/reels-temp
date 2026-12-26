import json,subprocess,numpy as np
x=np.frombuffer(subprocess.run("ffmpeg -v error -i src.mp4 -ac 1 -ar 48000 -f f32le -".split(),capture_output=True).stdout,np.float32)
n=len(x)//240;E=20*np.log10(np.sqrt((x[:n*240].reshape(n,240)**2).mean(1))+1e-9);FL=np.percentile(E,8);TH=max(FL+18,np.percentile(E,80)-26)
print('пол',round(FL,1),'голос',round(np.percentile(E,80),1),'порог',round(TH,1))
W=json.load(open('g_raw.json'));P=[p for p in json.load(open('g_e2e.json')) if p['w']!='—']
def pun(w):
    c=[p for p in P if abs(p['s']-w['s'])<.3];c=min(c,key=lambda p:abs(p['s']-w['s'])) if c else None;return c['w'][-1] if c and c['w'][-1] in '.,?!:' else ''
drop=lambda w:20.2<w['s']<24.2 or 45<w['s']<45.5
idx=[i for i,w in enumerate(W) if not drop(w)]
sm=np.convolve(E,np.ones(3)/3,'same')
def aend(w,lim):
    k=int((w['e']-.05)*200);e=k
    for q in range(k,min(int(lim*200),k+90,n)):
        if sm[q]>TH:e=q+1
        elif q-e>24:break
    return e/200
def aon(w,lim):
    k=int((w['s']+.05)*200);s=k
    for q in range(k,max(int(lim*200),k-60,0),-1):
        if sm[q]>TH:s=q
        elif s-q>20:break
    return s/200
SEC=['хочешь@7.64','хочешь@24.37','а@33.04','если@45.80']
sec=[float(s.split('@')[1]) for s in SEC]
segs=[];c=max(0,aon(W[0],0)-.08)
for a,b in zip(idx,idx[1:]):
    pe=aend(W[a],W[a+1]['s']);ns=aon(W[b],W[b-1]['e']);p=pun(W[a]);t=.34 if p and p in '.?!' else .24 if p else .16
    newsec=any(abs(W[b]['s']-s)<.03 for s in sec);t=.40 if newsec else t
    g=ns-pe
    if b!=a+1 or newsec or g-t>=.22:
        t=min(t,g) if b==a+1 else t;pa=min(.2,t*.6);segs.append([c,pe+pa]);c=ns-(t-pa);print(f"{pe:.2f} {W[a]['w']}|{W[b]['w']} {ns:.2f} пауза {g:.2f}→{t:.2f}{' СЕКЦИЯ' if newsec else ''}")
last=aend(W[-1],99);segs.append([c,min(last+.45,len(x)/48000-.02)])
out=[[int(round(a*30)),int(round(b*30))] for a,b in segs];out[-1][1]=min(out[-1][1],1693);tot=sum(b-a for a,b in out)
def om(v):
    o=0
    for a,b in out:
        if v<a/30:return o/30
        if v<=b/30:return o/30+v-a/30
        o+=b-a
    return o/30
words=[dict(w=W[i]['w'],t=round(om(aon(W[i],0) if i and W[i]['s']-W[i-1]['e']>.25 else W[i]['s']),3),e=round(om(W[i]['e']),3),src=W[i]['s']) for i in idx]
json.dump(dict(segs=out,words=words,total=tot/30,sec=[round(om(s),3) for s in sec]),open('plan.json','w'),ensure_ascii=False)
parts=[]
for a,b in out:
    y=x[a*1600:b*1600].copy();f=576;y[:f]*=np.linspace(0,1,f);y[-f:]*=np.linspace(1,0,f);parts.append(y)
v=np.concatenate(parts);print('итог',tot/30,len(v)/48000,out);subprocess.run("ffmpeg -v error -y -f f32le -ar 48000 -ac 1 -i - -c:a pcm_f32le voice.wav".split(),input=v.tobytes())
