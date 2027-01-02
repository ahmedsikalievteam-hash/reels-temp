import cv2,numpy as np,torch
C=cv2.imread('bg/s1_t.png');S={n:cv2.imread(f'bg/{n}_t.png') for n in('s2','s3','s4','s5')}
SIL=np.load('bg/sil.npz');H=np.load('bg/H.npz');Q={'s4':(0,0),'s2':(360,0),'s3':(0,640)}
L=torch.jit.load('/home/claude/models/big-lama.pt',map_location='cpu').eval();torch.set_num_threads(4)
def lama(im,m,pad=150):
    ys,xs=np.where(m>0)
    if not len(ys):return im
    y0,y1,x0,x1=max(0,ys.min()-pad),min(im.shape[0],ys.max()+pad),max(0,xs.min()-pad),min(im.shape[1],xs.max()+pad)
    y1=y0+(y1-y0)//8*8;x1=x0+(x1-x0)//8*8
    a=im[y0:y1,x0:x1];b=(m[y0:y1,x0:x1]>0).astype(np.float32)
    with torch.no_grad():o=L(torch.from_numpy(a[...,::-1].copy()).permute(2,0,1)[None].float()/255,torch.from_numpy(b)[None,None])[0].permute(1,2,0).numpy()[...,::-1]*255
    w=cv2.GaussianBlur(cv2.dilate(b,np.ones((3,3))),(0,0),1.2)[...,None]*(cv2.dilate(b,np.ones((5,5)))[...,None])
    r=im.copy();r[y0:y1,x0:x1]=np.clip(a*(1-w)+o*w,0,255).astype(np.uint8);return r
_c=cv2.VideoCapture('ref.mp4');_c.set(1,1187);_X=[]
for i in range(1187,1637):
    _,_f=_c.read()
    if i%4==0:_X.append(_f[230:340,60:215].copy())
_X=np.stack(_X);_p=np.percentile(_X,94,0);_lo=np.median(_X,0);_yy,_xx=np.mgrid[230:340,60:215]
WIN=((_p.mean(2)>75)&(_p.mean(2)-np.percentile(_X,15,0).mean(2)>35)&((_yy<299)|((_xx<92)&(_yy<336))))   # настоящее окно, видно, когда автор опускал голову
K=lambda n:cv2.getStructuringElement(2,(n,n))
bad=cv2.dilate(SIL['s1'],K(23));bad[238:330]=255;bad[330:425,220:720]=255;bad[930:1045,200:480]=255
out={}
for n,im in S.items():
    hole=cv2.dilate(cv2.morphologyEx(SIL[n],cv2.MORPH_CLOSE,K(9)),K(19))
    if n=='s5':
        hole=cv2.dilate(cv2.morphologyEx(SIL[n],cv2.MORPH_CLOSE,K(9)),K(11));w5=cv2.morphologyEx(WIN.astype(np.uint8),cv2.MORPH_CLOSE,K(5))>0
        im=im.copy();im[230:340,60:215][w5]=_p[w5];hole[230:340,60:215][w5]=0;S[n]=im
        # выше капюшона дыра не нужна: там всегда настоящий фон
        hole[:268]=0
    res=im.copy()
    if n in Q:
        x,y=Q[n];q=C[y:y+640,x:x+360];ok=255-bad[y:y+640,x:x+360]
        w=cv2.warpAffine(q,H[n],(720,1280),flags=cv2.INTER_CUBIC).astype(np.float32);v=cv2.warpAffine(ok,H[n],(720,1280),flags=0)
        v=cv2.erode(v,K(7))
        ring=(cv2.dilate(hole,K(41))>0)&(hole==0)&(v>0)
        g=[np.median(im[...,c][ring].astype(float))-np.median(w[...,c][ring]) for c in range(3)];w+=np.array(g)
        print(n,'поправка цвета',np.round(g,1),'из коллажа закрыто',round(float((v[hole>0]>0).mean()),2))
        a=cv2.GaussianBlur(((hole>0)&(v>0)).astype(np.float32),(0,0),1.5)[...,None]
        res=np.clip(res*(1-a)+w*a,0,255).astype(np.uint8);left=((hole>0)&(v==0)).astype(np.uint8)*255
    else:left=hole
    # остатки титров: очень светлые мелкие пятна в зоне титров
    if n in('s2','s4'):
        z=(slice(934,972),slice(205,388)) if n=='s2' else (slice(945,972),slice(200,255))
        t=np.zeros((1280,720),np.uint8);t[z]=255
        left|=t
    left=cv2.dilate(left,K(5))
    out[n]=lama(res,left);cv2.imwrite(f'bg/{n}.png',out[n])
# коллаж 1080×1920
R=np.zeros((1920,1080,3),np.uint8)
for n,(x,y) in Q.items():
    M=cv2.invertAffineTransform(H[n])*1.5
    R[int(y*1.5):int(y*1.5)+960,int(x*1.5):int(x*1.5)+540]=cv2.warpAffine(out[n],M,(540,960),flags=cv2.INTER_AREA,borderMode=cv2.BORDER_REPLICATE)
q=C.copy();m=cv2.dilate(SIL['s1'],K(19));m[:640]=0;t=np.zeros_like(m);t[938:968,355:460]=((C[938:968,355:460].min(2)>170)*255);m|=cv2.dilate(t,K(13))
q=lama(C[640:1280,360:720].copy(),m[640:1280,360:720]);p=q[18:622,:340]
R[960:,540:]=cv2.resize(p,(540,960),interpolation=cv2.INTER_LANCZOS4)
# левая лампа: половину закрывал автор — берём соседнюю такую же лампу с этого же фото
D=lambda v,o:int(round(v/2.2+o))
px0,px1,py0,py1=D(640,540),D(975,540),D(78,960),D(216,960);pt=R[py0:py1,px0:px1].copy();al=((pt.min(2)>95)*255).astype(np.uint8);al=cv2.morphologyEx(al,cv2.MORPH_CLOSE,K(7))
k=.74;pt=cv2.resize(pt,None,fx=k,fy=k,interpolation=cv2.INTER_AREA);al=cv2.GaussianBlur(cv2.resize(al,None,fx=k,fy=k,interpolation=cv2.INTER_AREA),(0,0),.8)
ys,xs=np.where(al>128);X0=D(607,540)-xs.max();Y0=D(253,960)-ys.max();m=np.zeros(R.shape[:2],np.uint8);m[D(140,960):D(262,960),540:X0+xs.min()+6]=255;m[D(148,960):D(262,960),540:D(612,540)]=255
R[960:,540:]=lama(R[960:,540:].copy(),m[960:,540:])
h,w=al.shape;A=(al/255.)[...,None];R[Y0:Y0+h,X0:X0+w]=(R[Y0:Y0+h,X0:X0+w]*(1-A)+pt*A).astype(np.uint8)
cv2.imwrite('bg/s1.png',R)
cv2.imwrite('rf/bg3.jpg',np.hstack([cv2.resize(R,(480,853),interpolation=3)]+[cv2.resize(out[n],(480,853),interpolation=3) for n in out]))
