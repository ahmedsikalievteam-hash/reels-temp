import json,wave,numpy as np
SR=48000;a=np.load("a.npy");db=np.load("db.npy");TH=45.3;TG=.075
# сцена, начало, конец звучащего (с)
T=json.load(open("takes.json"))
P=[]
for sc,s,e in T:
    i,j=int(s*200),int(e*200);q=db[i:j]>TH;f=int(np.argmax(q));l=len(q)-int(np.argmax(q[::-1]));k=f;st=f
    while k<l:
        if not q[k]:
            m=k
            while not q[m]:m+=1
            if (m-k)/200>=.1:P.append([sc,(i+st)/200,(i+k)/200]);st=m
            k=m
        else:k+=1
    P.append([sc,(i+st)/200,(i+l)/200])
K=[]
for n,(sc,s,e) in enumerate(P):
    K.append([sc,int(np.floor((s-.02)*30)),int(np.ceil((e+.02)*30)),s,e])
for u,v in zip(K,K[1:]):    # поджать стыки до ~0,075 с тишины
    while True:
        x,y=u[2]/30-u[4],v[3]-v[1]/30
        if x+y-TG<1/60 :break
        if x>=y and x-1/30>=.012:u[2]-=1
        elif y-1/30>=.012:v[1]+=1
        elif x-1/30>=.012:u[2]-=1
        else:break
n=0;ADD=[]
for k in K:
    n+=k[2]-k[1]
    if any(abs(n/30-t)<.02 for t in(35.0667,41.4667)):k[2]+=1;ADD.append(n/30)
json.dump(ADD,open('add.json','w'));Z=[];n=0;G=[]
for t,(sc,x,y,s,e) in enumerate(K):
    p=a[x*1600:y*1600].copy();p[:480]*=np.linspace(0,1,480);p[-480:]*=np.linspace(1,0,480);Z.append(p)
    G.append((round(n/30,2),round(x/30,2),round(y/30,2),sc));n+=y-x
json.dump([dict(sc=k[0],a=k[1],b=k[2]) for k in K],open("cuts.json","w"))
w=wave.open("voice.wav","wb");w.setnchannels(1);w.setsampwidth(2);w.setframerate(SR);w.writeframes(np.concatenate(Z).astype(np.int16).tobytes());w.close()
print("длина",n/30,"кусков",len(K));print(*G,sep="\n")
