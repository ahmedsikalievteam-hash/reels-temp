# рука в ролике против исходника: ищем места, где кожа погасла (быстро: каждый 2-й кадр, 360p)
import cv2,json,numpy as np,sys
from multiprocessing import Pool
F=[f for a,b in json.load(open('cuts.json')) for f in range(a,b)]
def job(k):
    import re
    o=[];c=cv2.VideoCapture(sys.argv[1]);p=cv2.VideoCapture('e3-v1.4.mp4');a,b=k;c.set(1,a);p.set(1,a)
    for n in range(a,b):
        c.grab();p.grab()
        if n%2:continue
        x=cv2.resize(c.retrieve()[1][960:],(540,480)).astype(int);y=cv2.resize(p.retrieve()[1][960:],(540,480)).astype(int)
        m=((y[...,2]>1.25*y[...,1])&(y[...,2]>110)&(y.max(2)-x.max(2)>45)).astype(np.uint8);m=cv2.morphologyEx(m,cv2.MORPH_OPEN,np.ones((3,3),np.uint8));s=cv2.connectedComponentsWithStats(m)[2][1:]
        if len(s) and s[:,4].max()>40:q=s[s[:,4].argmax()];o.append((round(n/30,2),int(q[4]),int(q[0])*2,int(q[1])*2+960))
    return o
if __name__=="__main__":
    N=len(F);Q=[(i*N//4,(i+1)*N//4) for i in range(4)]
    with Pool(4) as P:print([x for r in P.map(job,Q) for x in r] or "дыр нет")
