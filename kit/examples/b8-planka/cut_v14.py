import json,wave,subprocess,numpy as np
SR=48000; a=np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i","B.mp4","-ac","1","-ar",str(SR),"-f","s16le","-"],capture_output=True).stdout,np.int16).astype(np.float32); h=240
db=np.array([20*np.log10(np.sqrt((a[i:i+h]**2).mean()+1)) for i in range(0,len(a)-h,h)]); S=np.percentile(db,92); fl=np.percentile(db,10); th=max(S-32,fl+8); print("речь",round(S),"шум",round(fl),"порог",round(th))
W=json.load(open("wB.json")); ix=lambda t:min(range(len(W)),key=lambda k:abs(W[k]["s"]-t))
P=[(0.64,6.48),(11.73,14.65),(16.53,16.97),(23.73,30.64),(34.64,37.0),(40.16,41.63),(42.71,43.75),(49.95,54.15),(62.63,67.15),(70.79,73.47),(79.19,84.19),(85.19,88.59),(94.03,95.03),(97.07,100.14),(102.06,102.86),(104.14,106.54),(110.46,111.46),(112.62,118.06),(127.49,133.77),(138.24,143.0),(147.40,149.19)]
def quiet(t0,t1): # самое тихое место между двумя моментами
    i,j=int(t0*SR/h),int(t1*SR/h); return (i+int(np.argmin(db[i:j+1])))*h/SR
F=[];words=[];out=[]
for s,e in P:
    i0,i1=ix(s),ix(e); t0,t1=W[i0]["s"],W[i1]["e"]
    # границы голоса
    k=int((t0+.05)*SR/h)
    while k>0 and db[k]>th and k*h/SR>(W[i0-1]["e"]-.02 if i0 else 0): k-=1
    a0=k*h/SR
    k=int((t1-.05)*SR/h); lim=W[i1+1]["s"] if i1+1<len(W) else len(a)/SR
    while k<len(db)-1 and db[k]>th and k*h/SR<lim: k+=1
    b0=k*h/SR; out.append([round(a0,3),round(b0,3)," ".join(w["w"] for w in W[i0:i1+1])])
for o in out: print(o)
# паузы внутри
seg=[]
for a0,b0,_ in out:
    i,j=int(a0*SR/h),int(b0*SR/h); q=db[i:j]<th; k=0; cur=a0
    while k<len(q):
        if q[k]:
            m=k
            while m<len(q) and q[m]: m+=1
            if (m-k)*h/SR>=.21: seg.append([cur,a0+k*h/SR]); cur=a0+m*h/SR
            k=m
        else: k+=1
    seg.append([cur,b0])
# в кадры: 2–3 кадра тишины с каждой стороны
K=[]
for a0,b0 in seg:
    x,y=int(np.floor((a0-.045)*30)),int(np.ceil((b0+.05)*30)); x=max(x,0)
    if K and x<K[-1][1]: K[-1][1]=y; continue
    K.append([x,y])
json.dump({"frames":K},open("cuts.json","w")); print(len(K),"кусков",sum(y-x for x,y in K)/30,"с"); Z=[]
for x,y in K:
    p=a[x*1600:y*1600].copy(); p=np.pad(p,(0,(y-x)*1600-len(p))); f=384; p[:f]*=np.linspace(0,1,f); p[-f:]*=np.linspace(1,0,f); Z.append(p)
o=wave.open("base.wav","wb"); o.setnchannels(1);o.setsampwidth(2);o.setframerate(SR);o.writeframes(np.concatenate(Z).astype(np.int16).tobytes()); o.close()
