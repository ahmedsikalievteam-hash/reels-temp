# поджать паузы между фразами до ~0,2 с: выкинуть кадры внутри тишины там, где картинка до и после похожа
import json,wave,numpy as np,cv2
K0=json.load(open("cuts0.json"))["frames"]; S0=[n for a,b in K0 for n in range(a,b)]; J=np.array(sorted([*np.cumsum([b-a for a,b in K0])[:-1],628,1422]))   # +склейки самого исходника
w=wave.open("voice0.wav"); sr,ch=w.getframerate(),w.getnchannels(); A=np.frombuffer(w.readframes(w.getnframes()),np.int16).reshape(-1,ch).astype(np.float32); m=A.mean(1); h=sr//100
db=np.array([20*np.log10(np.sqrt((m[i:i+h]**2).mean()+1)) for i in range(0,len(m)-h,h)]); q=db<np.percentile(db,80)-30; q[6487:6489]=True; R=[]; i=0
while i<len(q):
    if q[i]:
        j=i
        while j<len(q) and q[j]: j+=1
        if (j-i>=23 or 6790<i<6800) and i>5 and j<len(q)-5: R.append((i/100,j/100))
        i=j
    else: i+=1
T=5; WIDE=(24.56,79.40); need=sorted({S0[k] for a,b in R for k in range(int(a*30),int(b*30)+2)}); c=cv2.VideoCapture("src.mp4"); F={}; FC={}; k=0; ns=set(need)
while k<=need[-1]:
    ok,f=c.read()
    if k in ns: FC[k]=cv2.cvtColor(f,cv2.COLOR_BGR2RGB); F[k]=cv2.resize(f,(180,320),interpolation=cv2.INTER_AREA)[40:250].astype(np.float32)
    k+=1
import mediapipe as mp,os
from mediapipe.tasks.python import vision,BaseOptions
D=vision.FaceLandmarker.create_from_options(vision.FaceLandmarkerOptions(base_options=BaseOptions(model_asset_path="/home/claude/models/face_landmarker.task"),num_faces=1)); NP={}
def nose(k):
    if k not in NP:
        r=D.detect(mp.Image(image_format=mp.ImageFormat.SRGB,data=FC[k])); q=r.face_landmarks[0]; NP[k]=np.array([np.mean([q[i].x for i in (1,4,6,168,33,263)])*720,np.mean([q[i].y for i in (1,4,6,168,33,263)])*1280])
    return NP[k]
cut=[]
for a,b in R:
    x0,y0=int(np.ceil(a*30))+2,int(b*30)-2; n=int(round((b-a)*30))-(8 if any(abs(a-w)<.03 for w in WIDE) else T)
    if 67.9<a<68: n=2
    if n<2: continue
    js=[j for j in J if a*30-1<=j<=b*30+1]; best=(9e9,)
    if js: x0=min(x0,int(js[0]))
    for x in range(x0,y0-n+1):
        if js and not x<=js[0]<=x+n: continue
        v=nose(S0[x+n])-nose(S0[x-1]); d=abs(v[0])+.35*abs(v[1])+.5*abs(F[S0[x-1]]-F[S0[x+n]]).mean(); best=min(best,(float(d),x))
    if len(best)<2: print("пропуск",a,b,n,js); continue
    cut.append((best[1],n)); print(f"{a:.2f}-{b:.2f} −{n/30:.2f} с, разница {best[0]:.1f}","стык" if js else "")
drop={x+i for x,n in cut for i in range(n)}; keep=[i for i in range(len(S0)) if i not in drop]; json.dump(keep,open("keep.json","w"))
s=[S0[i] for i in keep]; K=[[s[0],s[0]+1]]; seg=[[keep[0],keep[0]+1]]
for i,n in zip(keep[1:],s[1:]):
    if i==seg[-1][1]: seg[-1][1]=i+1
    else: seg.append([i,i+1])
    if n==K[-1][1]: K[-1][1]=n+1
    else: K.append([n,n+1])
json.dump({"frames":K},open("cuts.json","w")); P=[]
for x,y in seg:
    p=A[x*1600:y*1600].copy(); p=np.pad(p,((0,(y-x)*1600-len(p)),(0,0))); r=np.linspace(0,1,384)[:,None]; p[:384]*=r; p[-384:]*=r[::-1]; P.append(p)
X=np.concatenate(P)
with wave.open("voice.wav","wb") as o: o.setnchannels(ch);o.setsampwidth(2);o.setframerate(sr);o.writeframes(X.astype(np.int16).tobytes())
print("кусков",flush=True) or print("кусков",len(K),"длина",len(keep)/30,"было",len(S0)/30,flush=True)

os._exit(0)
