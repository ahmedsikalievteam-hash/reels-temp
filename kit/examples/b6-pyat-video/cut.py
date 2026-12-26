import cv2,numpy as np,json,subprocess,wave
# рез внутри тишины: (последний звук слева, первый звук справа, желаемая пауза)
G=[(13.21,20.02,.36),(29.68,30.03,.27),(44.46,46.18,.42),(52.36,52.93,.32),(56.72,57.13,.29),(61.87,65.06,.26),(70.73,71.81,.42),(76.74,76.97,.23),(87.34,88.40,.42),(90.83,91.18,.25),(99.45,99.97,.30)]
G=[g for g in G if g[1]-g[0]-g[2]>.03]
c=cv2.VideoCapture("src.mp4"); F={}; i=0; need=set()
for a,b,t in G: need|=set(range(int(a*30)-1,int(a*30)+16))|set(range(int(b*30)-16,int(b*30)+3))
while True:
    ok,f=c.read()
    if not ok: break
    if i in need: F[i]=cv2.resize(f,(270,480),interpolation=cv2.INTER_AREA).astype(np.float32)[:330]
    i+=1
N=i; K=[]; s=int(3.66*30)
for a,b,t in G:
    best=None; T=int(round(t*30))
    for L in range(1,T):            # L кадров после звука слева, T-L перед звуком справа
        x=int(np.ceil(a*30))+L; y=int(b*30)-(T-L)+1
        if x>=y or L<2 or T-L<2: continue
        d=abs(F[x-1]-F[y]).mean(); best=min(best or (9e9,),(d,x,y))
    print(a,b,"пауза",t,"разница",round(float(best[0]),2),best[1:]); K.append([s,best[1]]); s=best[2]
K.append([s,N]); K[6]=[1947,2122]; K[7]=[2143,2621]; K[8]=[2640,K[8][1]]   # склейки самого исходника: 932,1371,1775,2122,2621
json.dump({"frames":K},open("cuts.json","w")); print(K,sum(y-x for x,y in K)/30)
SR=48000; a=np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i","src.mp4","-ac","2","-ar",str(SR),"-f","s16le","-"],capture_output=True).stdout,np.int16).reshape(-1,2).astype(np.float32); P=[]
for x,y in K:
    q=a[x*1600:y*1600].copy(); q=np.pad(q,((0,(y-x)*1600-len(q)),(0,0))); f=480; r=np.linspace(0,1,f)[:,None]; q[:f]*=r; q[-f:]*=r[::-1]; P.append(q)
X=np.concatenate(P)
with wave.open("base.wav","wb") as w: w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes(X.astype(np.int16).tobytes())
