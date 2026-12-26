import cv2,numpy as np
F=np.load('/tmp/ref_f.npy',mmap_mode='r');rng=np.random.default_rng(0)
f=np.median(np.stack([np.asarray(F[k]) for k in range(985,1120,9)]),0).astype(np.float32)
c=cv2.imread('c08.png').astype(np.float32)
bv=lambda a:cv2.GaussianBlur(a.reshape(-1,1,3),(1,0),0,sigmaY=2)[:,0] if 0 else np.stack([np.convolve(np.pad(a[:,k],4,'edge'),np.ones(9)/9,'valid') for k in range(3)],1)
Lc=bv(np.median(f[:,20:60],1));Rc=bv(np.median(f[:,413:423],1))
y0=540
c[y0:1010,:60]=f[y0:1010,:60]
hol=np.zeros((1280,720),np.float32)
d=Rc[672]-Lc[672]
for y in range(y0,1003):
    xs=(1000-y)*720/550; xe=int(min(xs+1,424))
    if xe<=60: continue
    r=Rc[y] if y<672 else Lc[y]+d*max(0,1-(y-672)/170)
    x=np.arange(60,xe);w=((x-60)/364)[:,None];w=w*w*(3-2*w)
    ok=slice(60,xe);c[y,ok]=Lc[y]*(1-w)+r*w;hol[y,ok]=1
# склон: гладкая тёмная сторона
dark=np.median(f[700:760,470:520],(0,1))
yy,xx=np.mgrid[0:1280,0:720].astype(np.float32);sd=(yy-(1000-550*xx/720))*0.795   # расстояние до линии, px
h=cv2.dilate(cv2.imread('hole08.png',0),np.ones((9,9)))>0
near=(sd>-1.5)&(sd<26)&(xx>40)&(xx<436)
a=np.clip(sd+.5,0,1)[...,None];tgt=cv2.GaussianBlur(c,(0,0),9)
sl=np.zeros_like(c);ys=np.clip((yy+34).astype(int),0,1279);sl=cv2.GaussianBlur(c,(0,0),3)[ys,xx.astype(int)]
c=np.where(near[...,None],np.where(sd[...,None]<3,c*(1-a)+sl*a,sl),c)
S=slice(574,672),slice(424,512);c[S]=f[S]
c[y0:]+=rng.normal(0,1,(1280-y0,720,1))
cv2.imwrite('d08.png',c.clip(0,255).astype(np.uint8))
# --- бегун
c=cv2.imread('c01.png').astype(np.float32);m=np.load('/tmp/runm.npy').copy()
cv2.fillPoly(m,[np.array([[125,845],[108,858],[60,866],[25,880],[0,896],[0,935],[20,970],[90,955],[140,935],[170,900]])],1)
keep=np.zeros_like(m)
cv2.fillPoly(keep,[np.array([[247,516],[300,512],[338,522],[332,572],[262,568],[246,548]])],1)   # левая кисть
cv2.fillPoly(keep,[np.array([[382,415],[440,415],[440,480],[400,478],[380,462]])],1)          # правая кисть
cv2.fillPoly(keep,[np.array([[0,934],[14,960],[0,985]])],1)                                       # носок
neck=np.array([[230,280],[400,280],[400,372],[318,376],[296,362],[272,345],[230,335]]);cv2.fillPoly(keep,[neck],1)
m[keep>0]=0
A=cv2.GaussianBlur(cv2.erode(m,np.ones((3,3))).astype(np.float32),(0,0),1.1)[...,None]
g=cv2.cvtColor(c.astype(np.uint8),6);g=cv2.medianBlur(g,21);g=cv2.GaussianBlur(cv2.bilateralFilter(g,15,30,15),(0,0),4).astype(np.float32)
cl=10+g*0.20+np.clip(g-70,0,99)*0.12
cl=cl[...,None]+rng.normal(0,2.2,(1280,720,1))
out=c*(1-A)+np.minimum(cl,200)*A
# ворот
cv2.imwrite('d01.png',out.clip(0,255).astype(np.uint8))
# --- коллаж
own=cv2.imread('/home/user/moy-blog/brand/foto/2026-11-29-gory-govorit.jpg');H,W=own.shape[:2];print(W,H)
q=lambda im,sz,cx=.5,cy=.5:(lambda k:(lambda r:r[int((r.shape[0]-sz[1])*cy):][:sz[1],int((r.shape[1]-sz[0])*cx):][:,:sz[0]])(cv2.resize(im,(int(np.ceil(im.shape[1]*k)),int(np.ceil(im.shape[0]*k))),interpolation=cv2.INTER_AREA)))(max(sz[0]/im.shape[1],sz[1]/im.shape[0]))
tl=q(own,(540,960),.5,.5);U=lambda n:cv2.resize(cv2.imread(n),(540,960),interpolation=cv2.INTER_CUBIC)
cv2.imwrite('B00.png',np.vstack([np.hstack([tl,U('q_tr.png')]),np.hstack([U('q_bl.png'),U('q_br.png')])]))
for s,n in {1:'d01',2:'c02',3:'c03',4:'c04',5:'d05',6:'d06',7:'c07',8:'d08'}.items():
    im=cv2.imread(n+'.png');im[0:2]=im[2];im[-2:]=im[-3];im[:,0:2]=im[:,2:3];im[:,-2:]=im[:,-3:-2]   # убрать тёмную кайму кодека по краю
    cv2.imwrite(f'B{s:02d}.png',cv2.resize(im,(1080,1920),interpolation=cv2.INTER_CUBIC))
cv2.imwrite('rf/B.jpg',np.hstack([cv2.resize(cv2.imread(f'B{s:02d}.png'),(540,960),interpolation=cv2.INTER_AREA) for s in (0,1,5,8)]))
