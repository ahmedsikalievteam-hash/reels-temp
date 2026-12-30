import cv2,numpy as np,sys,json
c=cv2.VideoCapture(sys.argv[1]);P=json.load(open('plan.json'));cut=set(np.cumsum([b-a for a,b in P['segs']]).tolist());w=[];K=[];i=0
want=(5,190,300,1000,1062,1085,1092,1100,1300,1600)
while 1:
    ok,f=c.read()
    if not ok:break
    w.append(np.median(f[20:60:4,620:1000:4].reshape(-1,3),0));
    if i in want:K.append(cv2.resize(f,(430,764),interpolation=cv2.INTER_AREA))
    i+=1
w=np.array(w);d=np.abs(np.diff(w,axis=0)).max(1);print('кадров',i,'скачок стены внутри планов max',max((round(float(x),1),k+1) for k,x in enumerate(d) if k+1 not in cut),[(k+1,round(float(x),1)) for k,x in enumerate(d) if x>5 and k+1 not in cut])
cv2.imwrite('rf/v3.jpg',np.vstack([np.hstack(K[:5]),np.hstack(K[5:])]))
