import cv2,numpy as np,json,subprocess,wave
G=[(1.42,2.20,.50),(10.66,11.36,.36),(14.66,15.40,.46),(18.28,18.90,.38),(21.58,22.74,.52),(30.48,31.06,.42)]
c=cv2.VideoCapture("src_a.mov"); F={}
def fr(n):
    if n not in F: c.set(1,n); F[n]=cv2.resize(c.read()[1],(270,480),interpolation=cv2.INTER_AREA).astype(np.float32)
    return F[n]
K=[];s=4
for a,b,t in G:
    A,B=int(np.ceil(a*30))+3,int(b*30)-2; n=int(round((b-a-t)*30)); best=min(((abs(fr(x)-fr(x+n)).mean(),x) for x in range(A,B-n+1)),default=None); print(a,b,"убрать",n,"кадров; разница",round(float(best[0]),2),"рез",best[1])
    K.append([s,best[1]]); s=best[1]+n
K.append([s,1008]); K[3][1]=min(K[3][1],553); K[4]=[558,665]; K[5][0]=677; json.dump({"frames":K},open("cuts.json","w")); print(K,sum(y-x for x,y in K)/30)
SR=48000; a=np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i","src_a.mov","-ac","2","-ar",str(SR),"-f","s16le","-"],capture_output=True).stdout,np.int16).reshape(-1,2).astype(np.float32); P=[]
for x,y in K:
    q=a[x*1600:y*1600].copy(); q=np.pad(q,((0,(y-x)*1600-len(q)),(0,0))); f=576; r=np.linspace(0,1,f)[:,None]; q[:f]*=r; q[-f:]*=r[::-1]; P.append(q)
X=np.concatenate(P); e=5760; X[-e:]*=np.linspace(1,0,e)[:,None]
# стыки в тишине: кроссфейд не нужен
with wave.open("base.wav","wb") as w: w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes(X.astype(np.int16).tobytes())
