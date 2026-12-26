import cv2,numpy as np,torch
torch.set_num_threads(4)
m=torch.jit.load('/home/claude/models/big-lama.pt',map_location='cpu').eval()
def lama(img,h):
    H,W=img.shape[:2];ph=(8-H%8)%8;pw=(8-W%8)%8
    i=cv2.copyMakeBorder(img,0,ph,0,pw,cv2.BORDER_REFLECT);k=cv2.copyMakeBorder(h,0,ph,0,pw,cv2.BORDER_REFLECT)
    with torch.no_grad(): o=m(torch.from_numpy(i[...,::-1].copy()).permute(2,0,1)[None].float()/255,torch.from_numpy((k>0).astype(np.float32))[None,None])
    return (o[0].permute(1,2,0).numpy()[:H,:W,::-1]*255).clip(0,255).astype(np.uint8)
E=lambda n:cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(n,n))
def fill(img,h,scales,name):
    """грубо в малом масштабе → уточнение в следующем"""
    H,W=img.shape[:2];prev=None;rng=np.random.default_rng(1)
    s=scales; w=int(W*s)//8*8;hh=int(H*s)//8*8
    lo=lama(cv2.resize(img,(w,hh),interpolation=cv2.INTER_AREA),cv2.dilate(cv2.resize(h,(w,hh),interpolation=cv2.INTER_LINEAR),E(5)))
    up=cv2.resize(lo,(W,H),interpolation=cv2.INTER_CUBIC).astype(np.float32)
    det=(img.astype(np.float32)-cv2.GaussianBlur(img,(0,0),1.5).astype(np.float32)); g=det[cv2.dilate(h,E(61))-h>0]; sd=min(4,np.median(abs(g))*1.48)
    up+=rng.normal(0,sd,(H,W,1))
    a=cv2.GaussianBlur(cv2.dilate(h,E(5)).astype(np.float32)/255,(0,0),2)[...,None]; a=np.where(h[...,None]>0,1,a)
    out=(img*(1-a)+up*a).clip(0,255).astype(np.uint8);cv2.imwrite(name,out);return out
R=lambda s:(cv2.imread(f'bg{s:02d}.png'),cv2.dilate(cv2.imread(f'hole{s:02d}.png',0),E(9)))
F=np.load('/tmp/ref_f.npy',mmap_mode='r')
i,h=R(2);h[570:905,40:320]=255;fill(i,h,.35,'c02.png')
i,h=R(3);h[130:560,20:300]=255;h[336:398,300:515]=255;fill(i,h,.4,'c03.png')
i,h=R(4);h[230:640,0:300]=255;fill(i,h,.4,'c04.png')
i,h=R(6);h[600:960,70:200]=255;fill(i,h,.4,'c06.png')
i,h=R(7);fill(i,h,.35,'c07.png')
i,h=R(8);h[560:690,452:]=0;i[560:690,440:520]=np.where(h[560:690,440:520,None]>0,i[560:690,440:520],F[1050][560:690,440:520]);h[640:830,60:140]=255;fill(i,h,.35,'c08.png')
# коллаж: четверти
i,h=R(0)
bl=i[640:1280,0:360].copy();hb=h[640:1280,0:360].copy();hb[325:445,125:200]=255;fill(bl,hb,.6,'q_bl.png')
br=i[640:1280,360:720].copy();hb=h[640:1280,360:720].copy();hb[545:640,250:300]=255;hb[485:560,175:205]=255;fill(br,hb,.6,'q_br.png')
tr=i[0:640,360:720].copy();fill(tr,h[0:640,360:720].copy(),.6,'q_tr.png')
