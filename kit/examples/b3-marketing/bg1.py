import cv2,numpy as np
SC={'s1':(0,141),'s2':(141,494),'s3':(494,853),'s4':(853,1184),'s5':(1184,1640)}
c=cv2.VideoCapture('ref.mp4');A=[]
while len(A)<1642:
    ok,f=c.read()
    if not ok:break
    A.append(f)
TR=(slice(300,430),slice(505,720));ML=(slice(690,805),slice(25,190))
k=cv2.getStructuringElement(2,(17,17))
for n,(a,b) in SC.items():
    ix=np.linspace(a+2,b-3,70).astype(int);X=np.stack([A[i] for i in ix]);M=np.zeros(X.shape[:3],bool)
    st=X.astype(np.float32).std(0).mean(2);print(n,'дрожь фона (медиана std)',round(float(np.median(st[200:1080])),2),end=' ')
    for j,f in enumerate(X):
        g=f.min(2)
        m=np.zeros(g.shape,np.uint8);m[900:1080]=g[900:1080]>195
        M[j]=cv2.dilate(m,k)>0
        # где сейчас значок: иконка — белая рамка в известном месте
        tr=(g[322:368,622:666]>215).mean();ml=(g[702:748,42:86]>215).mean()
        M[j][TR]|=tr>.12
        M[j][ML]|=ml>.12
    print('значок TR/ML',M[:,360,600].mean().round(2),M[:,740,60].mean().round(2))
    Y=np.ma.masked_array(X,np.repeat(M[...,None],3,3));med=np.ma.median(Y,0);full=np.median(X,0)
    out=np.where(np.ma.getmaskarray(med),full,med.filled(0)).astype(np.uint8)
    cv2.imwrite(f'bg/{n}_t.png',out);cv2.imwrite(f'bg/{n}_std.png',np.clip(st*6,0,255).astype(np.uint8))
