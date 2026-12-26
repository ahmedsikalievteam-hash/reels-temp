import json,subprocess,numpy as np
A0=0.25907
x=np.frombuffer(subprocess.run("ffmpeg -v error -i src.mov -ac 1 -ar 48000 -f f32le -".split(),capture_output=True).stdout,np.float32)
n=len(x)//240;E=20*np.log10(np.sqrt((x[:n*240].reshape(n,240)**2).mean(1))+1e-9);FL=np.percentile(E,10);print('пол',round(FL,1),'голос',round(np.percentile(E,80),1),'длина',len(x)/48000)
W=json.load(open('src_v3_rnnt.json'));P=json.load(open('src_v3_e2e_rnnt.json'))
P=[p for p in P if p['w']!='—']
if len(P)==len(W)-1:
    k=[i for i,p in enumerate(P) if p['w'].startswith('что-то')][0];P[k:k+1]=[dict(P[k],w='что'),dict(P[k],w='-то.')]
assert len(P)==len(W),(len(P),len(W))
TH=max(FL+20,-50)
sm=np.convolve(E,np.ones(3)/3,'same')
i0=[i for i,w in enumerate(W) if w['w']=='нагрузку'][0];i1=[i for i,w in enumerate(W) if w['w']=='именно'][-1]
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
idx=list(range(i0+1))+list(range(i1,len(W)))
segs=[];c=0.0
for a,b in zip(idx,idx[1:]):
    pe=aend(W[a],W[a+1]['s']);ns=aon(W[b],W[b-1]['e'])
    pu=P[a]['w'][-1];t=.36 if pu in '.?!' else .24 if pu in ',:' else .16
    if W[a]['w']=='души': t=.34
    if P[b]['w'].lower() in('первая','вторая','и') and pu in '.!?' : t=.42
    g=ns-pe
    if b!=a+1 or g-t>=.2:
        pa=min(.2,t*.6);segs.append([c,pe+pa]);c=ns-(t-pa);print(f"{pe:.2f} {W[a]['w']} | {W[b]['w']} {ns:.2f} пауза {g:.2f}→{t}")
last=aend(W[-1],99);segs.append([c,min(last+.45,len(x)/48000)]);print('конец речи',last)
# длины кратны кадру, старт сегмента по видеокадру
out=[];t=0
for a,b in segs:
    fa=int(round((a+A0)*30)) if a>0 else 8;fb=int(round((b+A0)*30));out.append([fa,fb])
out[-1][1]=min(out[-1][1],1128)
tot=sum(b-a for a,b in out);print(out,tot/30)
def om(t):   # время аудио → время ролика
    v=t+A0;o=0
    for a,b in out:
        if v<a/30:return o/30
        if v<=b/30:return o/30+v-a/30
        o+=b-a
    return o/30
words=[dict(w=P[i]['w'],t=round(om(aon(W[i],0) if i and (W[i]['s']-W[i-1]['e']>.25) else W[i]['s']),3)) for i in idx]
json.dump(dict(segs=out,words=words,total=tot/30),open('plan.json','w'),ensure_ascii=False,indent=0)
print(' '.join(f"[{w['t']:.2f}]{w['w']}" for w in words))
# голос одной дорожкой
parts=[]
for a,b in out:
    s=int(round((a/30-A0)*48000));L=(b-a)*1600;y=np.zeros(L,np.float32);s0=max(0,s);z=x[s0:s+L];y[s0-s:s0-s+len(z)]=z
    f=int(.012*48000);r=np.linspace(0,1,f);y[:f]*=r if parts else 1;y[-f:]*=r[::-1];parts.append(y)
v=np.concatenate(parts);v.tofile('voice.f32')
