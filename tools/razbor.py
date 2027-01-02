# Разбор референса ДО монтажа: что, когда, как движется и как звучит. usage: razbor.py референс.mp4 папка
# Даёт: cuts.json (склейки), zoom.json (масштаб сцены покадрово), sound.json + no_vocals.wav (эффекты без голоса: удары по кадрам), листы list_*.jpg (каждый 2-й кадр).
# По этим цифрам делать свой ролик, а не по памяти и не по прошлым роликам. Сверка готового — tools/para.py
import sys,os,json,subprocess,glob,cv2,numpy as np
ref,out=sys.argv[1:3];os.makedirs(out,exist_ok=True);c=cv2.VideoCapture(ref);F=[];fps=c.get(5)
while 1:
    r,f=c.read()
    if not r:break
    F.append(cv2.resize(f,(540,960),interpolation=cv2.INTER_AREA))
g=[cv2.resize(f,(72,128)).astype(float) for f in F];d=[0]+[abs(a-b).mean() for a,b in zip(g,g[1:])];cut=[0]+[i for i in range(1,len(d)) if d[i]>18 and d[i]>2.5*np.median(d[max(0,i-6):i+7])]+[len(F)]
cut=[x for i,x in enumerate(cut) if i==0 or x-cut[i-1]>2];json.dump(cut,open(out+'/cuts.json','w'));print('кадров',len(F),'fps',fps,'склейки',cut)
S=cv2.SIFT_create(1500);Z={}
for a,b in zip(cut,cut[1:]):
    if b-a<8:continue
    k0,d0=S.detectAndCompute(cv2.cvtColor(F[b-1],6),None)
    if d0 is None or len(k0)<40:continue
    z=[]
    for i in list(range(a,min(b,a+24),2))+list(range(a+24,b,12)):
        k,dd=S.detectAndCompute(cv2.cvtColor(F[i],6),None)
        if dd is None:continue
        m=[x for x,y in cv2.BFMatcher().knnMatch(dd,d0,k=2) if x.distance<.7*y.distance]
        if len(m)<12:continue
        A,_=cv2.estimateAffinePartial2D(np.float32([k0[x.trainIdx].pt for x in m]),np.float32([k[x.queryIdx].pt for x in m]),ransacReprojThreshold=2)
        if A is not None:z.append([i,round(float(np.hypot(A[0,0],A[1,0])),3)])
    if z:Z[a]=z;v=[q[1] for q in z];print(f'сцена {a}–{b-1}: масштаб {v[0]} → {v[-1]}'+(' ОТЪЕЗД' if v[0]>1.05 else ' НАЕЗД' if v[0]<.95 else ' стоит'),v[:9])
json.dump(Z,open(out+'/zoom.json','w'))
n=0
for a in range(0,len(F),2*72):
    T=[]
    for i in range(a,min(len(F),a+144),2):x=cv2.resize(F[i],(200,356));cv2.putText(x,str(i),(3,16),0,.5,(0,0,255),2);T.append(x)
    while len(T)%12:T.append(T[0]*0)
    cv2.imwrite(f'{out}/list_{n}.jpg',np.vstack([np.hstack(T[j:j+12]) for j in range(0,len(T),12)]),[1,88]);n+=1
subprocess.run(['ffmpeg','-v','error','-y','-i',ref,'-ac','2','-ar','44100',out+'/ref.wav'])
if subprocess.run([sys.executable,'-m','demucs','--two-stems','vocals','-n','htdemucs','-o',out+'/dm',out+'/ref.wav'],capture_output=True).returncode==0:
    f=glob.glob(out+'/dm/*/ref/no_vocals.wav')[0];os.replace(f,out+'/no_vocals.wav');os.replace(f.replace('no_vocals','vocals'),out+'/vocals.wav')
    b=subprocess.run(['ffmpeg','-v','error','-i',out+'/no_vocals.wav','-ac','1','-ar','44100','-f','f32le','-'],capture_output=True).stdout;x=np.frombuffer(b,np.float32);h=735;e=20*np.log10(np.sqrt((x[:len(x)//h*h].reshape(-1,h)**2).mean(1))+1e-6);H=[];k=-9
    for i in range(4,len(e)-5):
        if e[i]>-48 and e[i]-e[i-4:i].min()>8 and i-k>6:H.append([round(i/60*30),round(float(e[i:i+6].max()))]);k=i
    json.dump(H,open(out+'/sound.json','w'));print('звуки автора [кадр, дБ]:',H,'\nподложка (медиана):',round(float(np.median(e))),'дБ')
else:print('demucs не сработал: pip install demucs, модель лежит в ~/.cache/huggingface')
