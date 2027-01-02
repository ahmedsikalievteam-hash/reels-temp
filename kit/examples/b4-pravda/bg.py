import cv2,numpy as np,torch
L=torch.jit.load('/home/claude/models/big-lama.pt',map_location='cpu').eval();torch.set_num_threads(4)
def lama(im,m,pad=120):
    ys,xs=np.where(m>0)
    if not len(ys):return im
    y0,y1,x0,x1=max(0,ys.min()-pad),min(im.shape[0],ys.max()+pad),max(0,xs.min()-pad),min(im.shape[1],xs.max()+pad);y1=y0+(y1-y0)//8*8;x1=x0+(x1-x0)//8*8
    a=im[y0:y1,x0:x1];b=(m[y0:y1,x0:x1]>0).astype(np.float32)
    with torch.no_grad():o=L(torch.from_numpy(a[...,::-1].copy()).permute(2,0,1)[None].float()/255,torch.from_numpy(b)[None,None])[0].permute(1,2,0).numpy()[...,::-1]*255
    w=cv2.GaussianBlur(cv2.dilate(b,np.ones((3,3))),(0,0),1)[...,None];r=im.copy();r[y0:y1,x0:x1]=np.clip(a*(1-w)+o*w,0,255).astype(np.uint8);return r
c=cv2.VideoCapture('ref.mp4');F=[]
while 1:
    ok,f=c.read()
    if not ok:break
    F.append(f)
S={'p1':(152,262),'p2':(495,645),'p4':(861,951)}
Z=(slice(880,1005),slice(60,660))
for n,(a,b) in S.items():
    A=np.stack(F[a+1:b-1]);med=np.median(A,0).astype(np.uint8);z=A[(slice(None),)+Z]
    t=np.stack([cv2.dilate((x.min(2)>120).astype(np.uint8),np.ones((9,9))) for x in z])>0
    const=t.all(0);k=(~t).sum(0);M=np.ma.median(np.ma.masked_array(z,np.repeat(t[...,None],3,3)),0).filled(0).astype(np.uint8)
    med[Z]=np.where((k>=2)[...,None],M,med[Z]);m=np.zeros(med.shape[:2],np.uint8);m[Z]=(k<2)*255
    print(n,'дорисовать точек',int((m>0).sum()));cv2.imwrite(f'bg/{n}_full.png',lama(med,m))
P=cv2.imread('bg/p2_full.png')
BG=np.median(np.stack([cv2.imread(f'bg/{n}_full.png') for n in S]),0).astype(np.uint8)
dg=np.zeros((1280,720),np.uint8);dg[25:96,505:705]=((BG[25:96,505:705].min(2)>75)*255);dg=cv2.dilate(dg,np.ones((13,13)));BG=lama(BG,dg,200)
sm=cv2.GaussianBlur(BG,(0,0),6);wz=cv2.GaussianBlur(cv2.dilate(dg,np.ones((9,9))).astype(np.float32)/255,(0,0),6)[...,None];BG=(BG*(1-wz)+sm*wz).astype(np.uint8)
cv2.imwrite('bg/frame.png',BG)
cv2.imwrite('rf/clean.jpg',np.hstack([cv2.resize(cv2.imread(f'bg/{n}_full.png'),(450,800)) for n in S]+[cv2.resize(BG,(450,800))]))
cv2.imwrite('rf/btn.png',np.vstack([np.hstack([cv2.putText(cv2.resize(F[i][1110:1280,390:690],(300,170)),str(i),(4,18),0,.6,(0,255,255),1) for i in r]) for r in([1443,1444,1446,1449,1453,1460,1466],[1467,1468,1470,1472,1474,1476,1479],[1483,1489,1490,1494,1500,1508,1513])]))
