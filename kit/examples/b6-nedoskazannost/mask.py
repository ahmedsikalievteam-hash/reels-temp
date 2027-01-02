import cv2,numpy as np
# статичный текст = пиксели, белые во всех кадрах; берём минимум яркости по времени
def mn(p,ks,size=(1080,1920)):
    c=cv2.VideoCapture(p);m=None
    for k in ks:
        c.set(1,k);f=cv2.resize(c.read()[1],size,interpolation=cv2.INTER_CUBIC).min(2);m=f if m is None else np.minimum(m,f)
    return m
def mk(m,y0,y1,th,d):
    a=np.zeros_like(m);a[y0:y1]=(m[y0:y1]>th)*255;a=cv2.morphologyEx(a,cv2.MORPH_OPEN,np.ones((2,2)));return cv2.dilate(a,cv2.getStructuringElement(2,(2*d+1,2*d+1)))
ks=list(range(3,1040,37))
A=mk(mn('oyt.mp4',ks),150,690,150,15);B=mk(mn('ott.mp4',ks),240,650,150,14)
kb=list(range(122,176,4))
A2=mk(mn('oyt.mp4',kb),665,740,150,13);B2=mk(mn('ott.mp4',kb),630,735,150,13)   # butter chicken
A2[:,:520]=0;B2[:,:400]=0
kv=list(range(1150,1200,6));A3=mk(mn('oyt.mp4',kv),340,440,185,10)
np.savez_compressed('masks.npz',A=A,B=B,A2=A2,B2=B2,A3=A3)
I=cv2.bitwise_and(A,B);print('доля: YT',(A>0).mean().round(3),'TT',(B>0).mean().round(3),'пересечение',(I>0).mean().round(4),'label',(cv2.bitwise_and(A2,B2)>0).sum())
c=cv2.VideoCapture('oyt.mp4');o=[]
for k,M in((20,A),(140,cv2.bitwise_or(A,A2)),(1170,A3)):
    c.set(1,k);f=c.read()[1].copy();f[M>0]=(0,0,255);o.append(f[100:800])
c=cv2.VideoCapture('ott.mp4')
for k,M in((20,B),(140,cv2.bitwise_or(B,B2))):
    c.set(1,k);f=cv2.resize(c.read()[1],(1080,1920));f[M>0]=(255,0,0);o.append(f[100:800])
cv2.imwrite('rf/mask.jpg',cv2.resize(np.hstack(o),None,fx=.36,fy=.36,interpolation=3))
