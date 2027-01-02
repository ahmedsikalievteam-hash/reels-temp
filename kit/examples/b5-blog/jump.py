import cv2,numpy as np,json,sys
S=json.load(open('cuts.json'));J=np.cumsum([b-a for a,b in S])[:-1];c=cv2.VideoCapture(sys.argv[1]);o=[];r=[]
for t in J:
    k=int(round(t*30));c.set(1,k-1);A=c.read()[1];B=c.read()[1];a,b=[cv2.cvtColor(x,6) for x in(A,B)]
    m=cv2.matchTemplate(a[500:1000,300:800],cv2.resize(cv2.imread('rf/nose.png',0),None,fx=1,fy=1),cv2.TM_CCOEFF_NORMED);_,_,_,(x,y)=cv2.minMaxLoc(m);x+=300;y+=500
    t1=a[y:y+190,x:x+200];m=cv2.matchTemplate(b[y-120:y+310,max(0,x-160):x+360],t1,cv2.TM_CCOEFF_NORMED);_,v,_,(p,q)=cv2.minMaxLoc(m);r.append((round(float(t),2),p+max(0,x-160)-x,q-120,round(v,2)));o.append(np.vstack([cv2.resize(z,(100,178)) for z in(A,B)]))
print('нос по готовой картинке:',r);cv2.imwrite('rf/joins.jpg',np.hstack(o))
