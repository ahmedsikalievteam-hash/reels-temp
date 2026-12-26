import cv2,numpy as np,torch,sys,os
torch.set_num_threads(1)
p,n=int(sys.argv[1]),int(sys.argv[2]);M=np.load('masks.npz');L=torch.jit.load('/home/claude/models/big-lama.pt',map_location='cpu').eval()
A,B,A2,B2,A3=[M[k] for k in('A','B','A2','B2','A3')]
KS=[*range(0,75),*range(434,474),302,179,*range(119,303)]
def lama(im,m,sc):
    ys,xs=np.where(m>0);y0,y1,x0,x1=max(0,ys.min()-60),min(1920,ys.max()+60),max(0,xs.min()-60),min(1080,xs.max()+60)
    a=im[y0:y1,x0:x1];h,w=a.shape[:2];H,W=[int(np.ceil(v*sc/8)*8) for v in(h,w)]
    t=cv2.resize(a,(W,H),interpolation=3)[...,::-1].copy();mm=(cv2.resize(m[y0:y1,x0:x1],(W,H),interpolation=cv2.INTER_AREA)>20).astype(np.float32)
    with torch.no_grad():r=L(torch.from_numpy(t).permute(2,0,1)[None].float()/255,torch.from_numpy(mm)[None,None])[0].permute(1,2,0).numpy()
    r=cv2.resize((np.clip(r,0,1)*255).astype(np.uint8)[...,::-1],(w,h),interpolation=2);q=cv2.GaussianBlur((m[y0:y1,x0:x1]>0).astype(np.float32),(0,0),1.5)[...,None];q=np.maximum(q,(m[y0:y1,x0:x1]>0)[...,None])
    o=im.copy();o[y0:y1,x0:x1]=(a*(1-q)+r*q).astype(np.uint8);return o
cy,ct=cv2.VideoCapture('oyt.mp4'),cv2.VideoCapture('ott.mp4')
for i,k in enumerate(KS[p::n]):
    if i==0 or KS[p::n][i-1]!=k-n or k in(302,179,119):cy.set(1,k);ct.set(1,k)
    else:
        for _ in range(n-1):cy.grab();ct.grab()
    f=cy.read()[1]
    if k>=1118:

        cv2.imwrite(f'clean/{k}.png',f);continue
    t=cv2.resize(ct.read()[1],(1080,1920),interpolation=cv2.INTER_CUBIC);a,b=A,B
    if 119<=k<=179:a,b=cv2.bitwise_or(A,A2),cv2.bitwise_or(B,B2)
    ring=(cv2.dilate(a,np.ones((25,25)))>0)&(a==0)&(b==0);t=np.clip(t+(f[ring].mean(0)-t[ring].mean(0)),0,255)
    q=cv2.GaussianBlur((a>0).astype(np.float32),(0,0),2)[...,None];o=(f*(1-q)+t*q).astype(np.uint8);a=cv2.dilate(a,np.ones((11,11)))
    I=cv2.dilate(cv2.bitwise_and(a,b),np.ones((3,3)));o=lama(o,I,.7 if k<76 or 400<k<500 else .45);cv2.imwrite(f'clean/{k}.png',o)
