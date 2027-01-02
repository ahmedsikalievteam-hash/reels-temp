# телефоны из референса: женщины в сетке и чужие имена закрыты
import cv2,numpy as np,glob
F_=sorted(glob.glob('th2/*.jpg'));rd=lambda i:cv2.imread('/tmp/cmp/f/%04d.jpg'%(i+1))
def blur(x,x0,y0,x1,y1,s=3.2):
    x0,y0,x1,y1=[int(v) for v in(x0,y0,x1,y1)]
    if y1-y0<2 or x1-x0<2:return
    x[y0:y1,x0:x1]=cv2.GaussianBlur(x[max(0,y0-8):y1+8,max(0,x0-8):x1+8],(0,0),s)[y0-max(0,y0-8):,x0-max(0,x0-8):][:y1-y0,:x1-x0]
def cov(i,w,h):
    t=cv2.imread(F_[i]);t=cv2.resize(t,(w,int(t.shape[0]*w/t.shape[1])),interpolation=cv2.INTER_AREA);o=(t.shape[0]-h)//2;return t[o:o+h]
# верх: сетка. якорь — плитка ChatGPT
A=rd(822);top0=118;g=cv2.cvtColor(A,cv2.COLOR_BGR2GRAY)
E=[]
for i in range(768,895):
    x=rd(i).copy();E.append(x)
import json
P={}
tp=rd(822)[222:318,325:396]
for i in range(798,826):
    x=rd(i);s=cv2.matchTemplate(x[150:561,325:396],tp[20:90],cv2.TM_CCOEFF_NORMED);_,v,_,l=cv2.minMaxLoc(s);P[i]=(round(v,2),l[1]+150-20)
print('top',P)
tb=rd(822)[745:830,262:358]
Q={}
for i in range(800,826):
    x=rd(i);s=cv2.matchTemplate(x[735:1117,262:358],tb[30:70],cv2.TM_CCOEFF_NORMED);_,v,_,l=cv2.minMaxLoc(s);Q[i]=(round(v,2),l[1]+735-30)
print('bot',Q)
R1,R2=rd(861),rd(878)
def same(x,r,b):
    a=x[b[1]:b[3],b[0]:b[2]].astype(float).ravel();c=r[b[1]:b[3],b[0]:b[2]].astype(float).ravel();return a.std()>3 and np.corrcoef(a,c)[0,1]>.8
t1,t2,t3,t4=cov(109,72,95),cov(76,72,95),cov(52,72,95),cov(24,95,150)
def paste(x,t,X,Y,y0,y1,r=0):
    h,w=t.shape[:2];a,b=max(Y,y0),min(Y+h,y1)
    if b<=a:return
    if r:
        m=np.zeros((h,w),np.uint8);cv2.rectangle(m,(r,0),(w-r-1,h-1),255,-1);cv2.rectangle(m,(0,r),(w-1,h-r-1),255,-1)
        for cx,cy in((r,r),(w-r-1,r),(r,h-r-1),(w-r-1,h-r-1)):cv2.circle(m,(cx,cy),r,255,-1,cv2.LINE_AA)
        m=m[a-Y:b-Y,:,None]/255.;x[a:b,X:X+w]=(x[a:b,X:X+w]*(1-m)+t[a-Y:b-Y]*m).astype(np.uint8)
    else:x[a:b,X:X+w]=t[a-Y:b-Y]
for k,x in enumerate(E):
    i=768+k
    if i in P and P[i][0]>.9:
        a=P[i][1];v=abs(P.get(i+1,P[i])[1]-P.get(i-1,P[i])[1])/2 if P.get(i+1,(0,0))[0]>.9 and P.get(i-1,(0,0))[0]>.9 else 0
        mb=lambda t:cv2.blur(t,(1,max(1,int(v*.2)))) if v>5 else t
        paste(x,mb(t1),252,a+97,166,561);paste(x,mb(t2),252,a+193,166,561);paste(x,mb(t3),396,a+193,166,561)
        y=a-226
        if y+24>171:
            blur(x,287,max(169,y-54),430,y+24,3.6)
            if y-54<170:c0=np.median(x[170:173,440:470],axis=(0,1));x[165:170,300:432]=c0;x[168:170,287:300]=c0
    if i in Q and Q[i][0]>.9:
        b=Q[i][1];paste(x,t4,362,b+178,745,1117,5)
        for y,bx in((b-68,(300,408)),(b-112,(272,322)),(b-112,(371,424)),(b+157,(272,320)),(b+157,(371,424)),(b+352,(272,320)),(b+352,(371,424))):
            h=32 if bx[1]==408 else 16;u=8 if h==32 else (5 if (bx[0]==371 and y==b+157) else 0);y-=u;h+=u
            if y+h>744 and y<1117:blur(x,bx[0],max(743,y),bx[1],min(1117,y+h),2.6)
    for r,bx in((R1,(281,478,336,494)),(R2,(298,498,375,511)),(R2,(298,534,375,547))):
        if same(x,r,bx):blur(x,*bx,2.6)
    bx=(264,1041,378,1056)
    if same(x,R1,bx) or same(x,R2,bx):blur(x,*bx,2.6)
    dy={101:79,102:52,103:19,104:6,105:1,106:0,107:0}.get(k)
    if dy is not None:
        for y0,y1 in((502,513),(538,549)):
            e=2 if dy>10 else 0
            if y0+dy-e<558:
                a_,b_=y0+dy-e,min(561,y1+dy+e);c_=x[a_:b_,283:384].copy();x[a_:b_,283:384]=cv2.blur(cv2.GaussianBlur(c_,(0,0),3.5,borderType=cv2.BORDER_REPLICATE),(25,1))
    cv2.imwrite('rp/%03d.png'%k,x)
o=[cv2.imread('rp/%03d.png'%k)[100:1130,240:480] for k in(26,36,40,46,50,55,57,60,70,92,100,110)];cv2.imwrite('/tmp/cmp/rp.jpg',np.hstack(o))
