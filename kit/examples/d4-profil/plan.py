import json,subprocess,numpy as np,cv2
SR=48000;h=240
a=np.frombuffer(subprocess.run("ffmpeg -v error -i src.mp4 -ac 1 -ar 48000 -f f32le -".split(),capture_output=True).stdout,np.float32)
pa=np.pad(a,120);db=np.array([20*np.log10(np.sqrt((pa[i:i+2*120+h-240+240]**2).mean())+1e-7) for i in range(0,len(a)-h,h)]);S=np.percentile(db,92);TH=S-27;print('речь',round(S,1),'порог',round(TH,1),'пол',round(np.percentile(db,10),1))
W=json.load(open('s_raw.json'));U=[(3.72,7.9),(14.75,16.7),(19.38,22.7),(25.25,27.6),(30.21,32.8),(35.85,38.2),(58.62,63.6),(67.57,69.8),(75.89,81.7),(84.25,86.2),(101.17,103.7),(106.29,111.3),(115.94,118.9),(121.98,126.0),(134.85,138.3),(151.72,154.2),(156.63,158.9),(161.82,163.4),(179.44,182.7),(196.94,200.6)]
Q=[];TG=.07
for k,(s,e) in enumerate(U):
    w=[x for x in W if s-.03<=x['s']<e];prv=max([x['e'] for x in W if x['e']<=w[0]['s']]+[0]);nxt=min([x['s'] for x in W if x['s']>=w[-1]['e']]+[len(a)/SR])
    i0=int(max(w[0]['s']-.35,(prv+.05))*200);i1=int(min(w[-1]['e']+.45,nxt-.05)*200);v=db[i0:i1]>TH
    # первый/последний устойчивый голос
    r=np.convolve(v,np.ones(4),'valid')>=3;f=i0+np.argmax(r);l=i0+len(r)-np.argmax(r[::-1])+3;pass;pass
    lo=db[i0:i1]>S-35;r2=np.convolve(lo,np.ones(3),'valid')>=3;f=min(f,i0+np.argmax(r2)) if f-(i0+np.argmax(r2))<24 else f;r3=np.convolve(db[i0:i1]>S-31,np.ones(3),'valid')>=3;l=i0+len(r3)-np.argmax(r3[::-1])+2
    # паузы внутри
    q=db[f:l]>TH;c=f;run=0
    for m in range(len(q)):
        if q[m]:
            if run*.005>=.115:
                p0=f+m-run;p1=f+m;Q.append([k,c/200,p0/200]);c=p1;print(f'  внутри {k}: пауза {run*5} мс на {p0/200:.2f}')
            run=0
        else:run+=1
    Q.append([k,c/200,l/200])
out=[]
for j,(k,s,e) in enumerate(Q):
    fs=int(np.floor((s-.035)*30));fe=int(np.ceil((e+.035)*30));
    out.append([fs,fe,k,s,e])
for x,y in zip(out,out[1:]):
    while (x[1]/30-x[4])+(y[3]-y[0]/30)>TG+.034:
        if x[1]/30-x[4]>=y[3]-y[0]/30 and x[1]/30-x[4]-1/30>=.015:x[1]-=1
        elif y[3]-y[0]/30-1/30>=.015:y[0]+=1
        else:break
out[0][0]-=2;out[-1][1]=int(np.ceil(out[-1][4]*30))+4
n=0;o=[]
for x in out:
    x.append(n);n+=x[1]-x[0]
print('кусков',len(out),'длина',n/30);print('тишина на стыках',[round((x[1]/30-x[4])+(y[3]-y[0]/30),3) for x,y in zip(out,out[1:])])
words=[]
for x in W:
    for fs,fe,k,s,e,o0 in out:
        if fs/30-.02<=x['s']<fe/30-.02 and U[k][0]-.03<=x['s']<U[k][1]:words.append(dict(w=x['w'],t=round(max(x['s']-fs/30,0)+o0/30,3),e=round(min(x['e'],fe/30)-fs/30+o0/30,3),k=k));break
v=[]
for fs,fe,*_ in out:
    y=a[fs*1600:fe*1600].copy();y=np.pad(y,(0,(fe-fs)*1600-len(y)));y[:288]*=np.linspace(0,1,288);y[-288:]*=np.linspace(1,0,288);v.append(y)
v=np.concatenate(v);subprocess.run("ffmpeg -v error -y -f f32le -ar 48000 -ac 1 -i - -c:a pcm_f32le voice.wav".split(),input=v.tobytes())
json.dump(dict(segs=[x[:3]+[x[5]] for x in out],words=words,n=n),open('plan.json','w'),ensure_ascii=False)
print(' '.join(f"[{w['t']:.2f}]{w['w']}" for w in words))
