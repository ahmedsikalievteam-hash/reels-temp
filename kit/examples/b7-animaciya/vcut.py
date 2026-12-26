import json,wave,numpy as np
w=wave.open("v48.wav"); sr=48000; a=np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(np.float32); h=240
db=np.array([20*np.log10(np.sqrt((a[i:i+h]**2).mean()+1)) for i in range(0,len(a)-h,h)]); S=np.percentile(db,85); fl=np.percentile(db,4); th=max(S-32,fl+9); print("речь",round(S,1),"шум",round(fl,1),"порог",round(th,1))
W=json.load(open("w.json")); q=db<th; R=[]; i=0
while i<len(q):
    j=i
    while j<len(q) and q[j]: j+=1
    if j-i>=36: R.append([i*h/sr,j*h/sr])
    i=max(j,i+1)
# склеить паузы, между которыми только вдох или щелчок (нет слова)
M=[R[0]]
for r in R[1:]:
    if not any(x["s"]<r[0]-.02 and x["e"]>M[-1][1]+.02 for x in W) and r[0]-M[-1][1]<.6: M[-1][1]=r[1]
    else: M.append(r)
FS=[k for k,x in enumerate(W) if x["w"]=="но" and k+4<len(W) and W[k+1]["w"]=="потом"]; print("фальстарт с",W[FS[0]]["s"],"до",W[FS[1]]["s"])
drop=[(W[FS[0]]["s"],W[FS[1]]["s"])]; json.dump({"sil":M,"drop":drop},open("sil.json","w"))
P=.165; keep=[]; pos=None
end=[m for m in M if m[1]>len(a)/sr-.3]; T1=(end[0][0]+.28) if end else len(a)/sr
s=M[0][1]-.06 if M[0][0]<.1 else 0; segs=[]
for x,y in M:
    if y<=s+.1 or x>=T1-.3: continue
    if any(d0-.3<=x and y<=d1+.02 for d0,d1 in drop): 
        if x>=drop[0][0]-.05 and y<drop[0][1]-.05: continue
    if y-x>P+.03:
        segs.append((s,x+P*.55)); s=y-P*.45
segs.append((s,T1))
# вырезать фальстарт целиком
out=[]
for x,y in segs:
    d0,d1=drop[0]
    if x>=d0-.25 and y<=d1+.12: print("выкинуто",round(x,2),round(y,2)); continue
    out.append((x,y))
json.dump(out,open("segs.json","w")); Z=[]
for x,y in out:
    p=a[int(x*sr):int(y*sr)].copy(); f=240; p[:f]*=np.linspace(0,1,f); p[-f:]*=np.linspace(1,0,f); Z.append(p)
z=np.concatenate(Z); o=wave.open("cut.wav","wb"); o.setnchannels(1);o.setsampwidth(2);o.setframerate(sr);o.writeframes(z.astype(np.int16).tobytes()); o.close(); print("было",len(a)/sr,"стало",len(z)/sr,"кусков",len(out))
