import json,wave,subprocess,numpy as np
SR=48000; a=np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i","B.mp4","-ac","1","-ar",str(SR),"-f","s16le","-"],capture_output=True).stdout,np.int16).astype(np.float32); h=240
db=np.array([20*np.log10(np.sqrt((a[max(0,i-120):i+h+120]**2).mean()+1)) for i in range(0,len(a)-h,h)]); S=np.percentile(db,92)
K=json.load(open("cuts_v1.4.json"))["frames"]; TH=S-27; print("порог",round(TH),"речь",round(S))
n=0
for k,(x,y) in enumerate(K):
    i,j=int(x/30*SR/h),int(y/30*SR/h); q=db[i:j]>TH; f=np.argmax(q); l=len(q)-np.argmax(q[::-1]); inner=[]; r=0
    for m,v in enumerate(q[f:l]):
        r=0 if v else r+1
        if (m+1>=l-f or q[f+m+1] if f+m+1<len(q) else 0) and r*h/SR>=.11: inner.append((round((x/30+(f+m-r+1)*h/SR),3),round(r*h/SR,2),round(n/30+(f+m-r+1)*h/SR,2)))
    print(k,f"вых {n/30:.2f} нач тишина {f*h/SR:.3f} кон {(len(q)-l)*h/SR:.3f}",inner); n+=y-x
# ---- ужать: на стыке остаётся ~0,08 с тишины, внутри фраз тоже
import sys
TG=.075; P=[]; main=[]
def edges(x,y):
    i,j=int(x/30*SR/h),int(y/30*SR/h); q=db[i:j]>TH; return np.argmax(q)*h/SR,np.argmax(q[::-1])*h/SR
SPL={0:(4.17,4.38),1:(12.31,12.46),23:(132.63,132.83)}
Q=[]
for k,(x,y) in enumerate(K):
    if k in SPL:
        # тишина внутри фразы: режем посередине, дальше ужимается как обычный стык
        i,j=int(SPL[k][0]*SR/h),int(SPL[k][1]*SR/h); c=int(round((i+np.argmin(np.convolve(db[i:j],np.ones(5)/5,"same")[3:-3])+3)*h/SR*30)); Q+=[[x,c,0],[c,y,1]]
    else: Q.append([x,y,1])
for t in range(len(Q)-1):
    e=edges(*Q[t][:2])[1]; s=edges(*Q[t+1][:2])[0]; n=int(round((e+s-TG)*30))
    while n>0:
        if e>=s and e-1/30>=.018: Q[t][1]-=1; e-=1/30
        elif s-1/30>=.018: Q[t+1][0]+=1; s-=1/30
        elif e-1/30>=.018: Q[t][1]-=1; e-=1/30
        else: break
        n-=1
for q in Q:
    if q[0]==3814: q[0]=3823   # «но при» из первой попытки (GigaAM его не видел)
    if q[1]==3020: q[1]=3018   # после «процесса» попадал обрывок фальстарта «ко…»
json.dump({"frames":[q[:2] for q in Q],"main":[q[2] for q in Q]},open("cuts.json","w"))
Z=[]; n=0; g=[]
for t,(x,y,_) in enumerate(Q):
    p=a[x*1600:y*1600].copy(); p=np.pad(p,(0,(y-x)*1600-len(p))); f=288; g0=1300 if x==3823 else f; p[:g0]*=np.linspace(0,1,g0); p[-f:]*=np.linspace(1,0,f); Z.append(p); n+=y-x
    if t+1<len(Q): g.append((round(n/30,2),round(edges(x,y)[1]+edges(*Q[t+1][:2])[0],3)))
o=wave.open("base.wav","wb"); o.setnchannels(1);o.setsampwidth(2);o.setframerate(SR);o.writeframes(np.concatenate(Z).astype(np.int16).tobytes()); o.close()
print("длина",n/30,"тишина на стыках:",*[f"{a}:{float(b)}" for a,b in g])
