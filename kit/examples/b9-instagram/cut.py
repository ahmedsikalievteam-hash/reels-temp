import json,wave,subprocess,numpy as np
SR=48000; a=np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i","B.mp4","-ac","1","-ar",str(SR),"-f","s16le","-"],capture_output=True).stdout,np.int16).astype(np.float32); h=240
db=np.array([20*np.log10(np.sqrt((a[max(0,i-120):i+h+120]**2).mean()+1)) for i in range(0,len(a)-h,h)]); S=np.percentile(db,92); TH=S-27; print("речь",round(S),"порог",round(TH),"шум",round(np.percentile(db,10)))
W=json.load(open("wB.json")); ix=lambda t:min(range(len(W)),key=lambda k:abs(W[k]["s"]-t))
P=eval(open("plan.txt").read())
Q=[]
for s,e in P:
    i0,i1=ix(s),ix(e); t0,t1=W[i0]["s"],W[i1]["e"]; lo=W[i0-1]["e"] if i0 else 0; hi=W[i1+1]["s"] if i1+1<len(W) else len(a)/SR
    k=int((t0+.06)*SR/h); r=0
    while k>0 and k*h/SR>lo-.02:       # назад до тишины ≥40 мс
        r=r+1 if db[k]<=TH else 0
        if r>=8: break
        k-=1
    a0=(k+r)*h/SR
    k=int((t1-.06)*SR/h); r=0
    while k<len(db)-1 and k*h/SR<hi+.02:
        r=r+1 if db[k]<=TH else 0
        if r>=12: break
        k+=1
    b0=min((k-r)*h/SR,hi-.03)
    a0=max(a0,lo+.01)
    # паузы внутри
    i,j=int(a0*SR/h),int(b0*SR/h); cur=a0; m=i
    while m<j:
        if db[m]<=TH:
            n=m
            while n<j and db[n]<=TH: n+=1
            if (n-m)*h/SR>=.125: Q.append([cur,m*h/SR," ".join(w["w"] for w in W if cur-.1<=w["s"]<m*h/SR)]); cur=n*h/SR
            m=n
        else: m+=1
    Q.append([cur,b0," ".join(w["w"] for w in W if cur-.1<=w["s"]<b0)])
    Q[-1].append("|")
# в кадры: на стыке ~0,08 с тишины
K=[]
for q in Q: K.append([q[0]*30,q[1]*30])
F=[]
for t,(x,y) in enumerate(K):
    x0=int(np.floor(x-.55)); y0=int(np.ceil(y+.55))
    F.append([max(0,x0),y0])
for t in range(len(F)-1):
    tot=lambda:(F[t][1]-K[t][1]+K[t+1][0]-F[t+1][0])/30
    while tot()>.098:
        if F[t][1]-K[t][1]>=K[t+1][0]-F[t+1][0] and F[t][1]-K[t][1]-1>.3: F[t][1]-=1
        elif K[t+1][0]-F[t+1][0]-1>.3: F[t+1][0]+=1
        elif F[t][1]-K[t][1]-1>.3: F[t][1]-=1
        else: break
M=[]   # слить куски, если между ними не вырезано
for f,q in zip(F,Q):
    if M and f[0]<=M[-1][1]: M[-1][1]=f[1]
    else: M.append(f[:])
json.dump({"frames":M},open("cuts.json","w")); Z=[]; n=0
for x,y in M:
    p=a[x*1600:y*1600].copy(); p=np.pad(p,(0,(y-x)*1600-len(p))); f=300; p[:f]*=np.linspace(0,1,f); p[-f:]*=np.linspace(1,0,f); Z.append(p); w=" ".join(u["w"] for u in W if x/30-.05<=u["s"]<y/30); print(f"{n/30:6.2f} [{x/30:.2f}-{y/30:.2f}] {w}"); n+=y-x
print("длина",n/30,len(M))
o=wave.open("base.wav","wb"); o.setnchannels(1);o.setsampwidth(2);o.setframerate(SR);o.writeframes(np.concatenate(Z).astype(np.int16).tobytes()); o.close()
