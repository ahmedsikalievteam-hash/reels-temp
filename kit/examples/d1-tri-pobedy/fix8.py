import cv2,numpy as np
rng=np.random.default_rng(0)
c=cv2.imread('c01b.png');gc=np.zeros((1280,720),np.uint8)
body=np.array([[262,300],[330,335],[372,430],[425,410],[440,470],[385,530],[345,600],[345,680],[385,720],[385,790],[345,820],[372,900],[365,990],[340,1010],[318,985],[290,900],[250,800],[215,880],[170,930],[10,975],[0,975],[0,880],[110,850],[150,740],[185,620],[225,560],[95,520],[98,460],[180,360],[240,320]])
cv2.fillPoly(gc,[body],3)
for p in ([(265,350),(200,410),(130,480)],[(130,500),(230,535),(300,540)],[(290,400),(310,470),(270,560)],[(270,620),(230,720),(330,740)],[(200,790),(140,860),(30,930)],[(290,800),(325,900),(345,960)],[(330,400),(300,350)],[(335,520),(310,560)]):cv2.polylines(gc,[np.array(p)],False,1,12)
bm=np.zeros((1,65));fm=np.zeros((1,65));cv2.grabCut(c,gc,None,bm,fm,6,cv2.GC_INIT_WITH_MASK)
m=((gc==1)|(gc==3)).astype(np.uint8);cv2.fillPoly(m,[np.array([[125,845],[108,858],[60,866],[25,880],[0,896],[0,935],[20,970],[90,955],[140,935],[170,900]])],1)
n,l,st,_=cv2.connectedComponentsWithStats(m);m=(l==1+np.argmax(st[1:,4])).astype(np.uint8);m=cv2.morphologyEx(cv2.morphologyEx(m,cv2.MORPH_OPEN,np.ones((5,5))),cv2.MORPH_CLOSE,np.ones((9,9)))
m=(cv2.GaussianBlur(m.astype(np.float32),(0,0),2.5)>.5).astype(np.uint8)
k=np.zeros_like(m)
cv2.fillPoly(k,[np.array([[268,518],[300,506],[330,505],[366,522],[368,550],[345,558],[318,556],[290,548],[268,542]])],1)  # левая кисть
cv2.fillPoly(k,[np.array([[382,415],[440,415],[440,480],[400,478],[380,462]])],1)
cv2.fillPoly(k,[np.array([[0,934],[14,960],[0,985]])],1);cv2.fillPoly(k,[np.array([[230,280],[400,280],[400,372],[318,376],[296,362],[272,345],[230,335]])],1)
m[k>0]=0;m[1005:]=0
A=cv2.GaussianBlur(cv2.erode(m,np.ones((3,3))).astype(np.float32),(0,0),1)[...,None]
g=cv2.cvtColor(c,6);g=cv2.medianBlur(g,13);g=cv2.GaussianBlur(cv2.bilateralFilter(g,13,34,9),(0,0),1.8).astype(np.float32)
cl=9+g*.30
# складки/кант: лёгкая светотень по контурам руки, чтобы не сливалась с корпусом
cl=cl[...,None]+cv2.GaussianBlur(rng.normal(0,4,(1280,720)).astype(np.float32),(0,0),.7)[...,None]
o=c*(1-A)+cl*A;cv2.imwrite('d01.png',o.clip(0,255).astype(np.uint8))
# ---- коллаж: крыша и рябь
b=cv2.imread('q_bl.png').astype(np.float32);S=4
yy,xx=np.mgrid[0:640,0:360].astype(np.float32);ln=398.5-(xx-151.5)*(16.5/54.5)
src=b.copy();d=yy-ln                                     # >0 — стена
up=b[np.clip((ln-13-np.abs(d)*.3).astype(int),0,639),xx.astype(int)];dn=b[np.clip((ln+14+np.abs(d)*.3).astype(int),0,639),np.clip(xx,162,359).astype(int)]
lf=b[yy.astype(int),np.clip(136-np.abs(xx-151),0,359).astype(int)]
wall=np.clip(d+.5,0,1)*np.clip(xx-151+.5,0,1);z=(np.abs(d)<12)&(xx>=151)&(xx<207)|((np.abs(xx-151.5)<13)&(yy>386)&(yy<424))
o=b.copy();skyc=np.where((xx<151)[...,None],lf,up);o[z]=(skyc*(1-wall[...,None])+dn*wall[...,None])[z]
o[:, :]=o;cv2.imwrite('e_bl.png',o.clip(0,255).astype(np.uint8))
r=cv2.imread('q_br.png').astype(np.float32);a=np.zeros((640,360),np.float32);a[484:558,166:214]=1;a=cv2.GaussianBlur(a,(0,0),4)[...,None]
r=r*(1-a)+np.roll(r,-52,1)*a;cv2.imwrite('e_br.png',r.astype(np.uint8))
cv2.imwrite('rf/coll.png',np.hstack([cv2.resize(cv2.imread('e_bl.png')[320:520,90:300],None,fx=4,fy=4),cv2.resize(cv2.imread('e_br.png')[440:640,120:330],None,fx=4,fy=4)]))
B0=cv2.imread('B00.png');U=lambda n:cv2.resize(cv2.imread(n),(540,960),interpolation=cv2.INTER_CUBIC);B0[960:]=np.hstack([U('e_bl.png'),U('e_br.png')]);cv2.imwrite('B00.png',B0)
for s,n in {1:'d01',2:'d02',6:'d06',7:'d07'}.items():
    im=cv2.imread(n+'.png');im[0:2]=im[2];im[-2:]=im[-3];im[:,0:2]=im[:,2:3];im[:,-2:]=im[:,-3:-2]
    cv2.imwrite(f'B{s:02d}.png',cv2.resize(im,(1080,1920),interpolation=cv2.INTER_CUBIC))
cv2.imwrite('rf/t3.jpg',np.hstack([cv2.imread('d02.png')[450:1250],cv2.imread('d07.png')[450:1250]]))
