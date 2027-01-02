import cv2,numpy as np
from PIL import Image,ImageDraw
S=1.5;P={n:cv2.imread(f'bg/{n}_full.png').astype(np.float32) for n in('p1','p2','p4')}
R=cv2.resize(cv2.imread('bg/frame.png').astype(np.float32),(1080,1920),interpolation=cv2.INTER_CUBIC)
im=Image.new('L',(2160,3840));ImageDraw.Draw(im).rounded_rectangle([216,318,1943,3521],39,fill=255);M=cv2.resize(np.asarray(im),(1080,1920),interpolation=3).astype(np.float32)[...,None]/255
ref=np.concatenate([P[n][110:1170,76:644].reshape(-1,3) for n in('p2','p4')]);W3=np.float32([.114,.587,.299]);L=ref@W3;lut=np.zeros((256,3),np.float32)
for v in range(256):
    k=abs(L-v)<4;lut[v]=ref[k].mean(0) if k.sum()>200 else np.nan
ok=np.where(~np.isnan(lut[:,0]))[0]
for c in range(3):lut[:,c]=np.interp(np.arange(256),ok,lut[ok,c])
lut=cv2.GaussianBlur(lut,(1,15),4)
# насыщенность светлых тонов держим как в тёмных: иначе новые картинки сереют
g=lut@W3;lut=np.clip(g[:,None]+(lut-g[:,None])*np.interp(np.arange(256),[0,60,150,255],[1,1.05,1.22,1.25])[:,None],0,255)
qs=np.quantile(L,np.linspace(0,1,256));yy=np.arange(1602)/1.5+106
def card(c,mix,keep,k,gain):
    c=c.astype(np.float32);l=c@W3;h=np.quantile(l,np.linspace(0,1,256));eq=np.interp(l,np.maximum.accumulate(h+np.arange(256)*1e-3),qs);lin=l/max(np.quantile(l,.995),1)*np.quantile(L,.99)
    d=1-k*np.clip((yy-790)/120,0,1)*(1-.35*np.clip((yy-1030)/140,0,1));t=np.clip((eq*mix+lin*(1-mix))*gain*d[:,None],0,255)      # затемнение низа — до самого края карточки
    o=np.stack([np.interp(t,np.arange(256),lut[:,q]) for q in range(3)],-1)
    if keep:o=o*(1-keep)+np.clip(c/np.maximum(l[...,None],1)*t[...,None],0,255)*keep
    z=np.zeros_like(R);z[159:1761,108:972]=o;return R*(1-M)+z*M
A=cv2.imread('pin/c_0.png');h=1560;w=int(h*864/1602);cx=605
cv2.imwrite('bg/p5.png',card(cv2.resize(A[10:10+h,cx-w//2:cx-w//2+w],(864,1602),interpolation=cv2.INTER_AREA),.35,.25,.58,1))
B=cv2.imread('pin/a_13.png');B=cv2.fastNlMeansDenoisingColored(B,None,14,14,5,21);B=cv2.bilateralFilter(B,9,35,7)
y0,y1=26,1118;w=int((y1-y0)*864/1602);cx=int(205/408*B.shape[1]);c=cv2.resize(B[y0:y1,cx-w//2:cx-w//2+w],(864,1602),interpolation=cv2.INTER_LANCZOS4);c=np.clip(c.astype(np.float32)*1.5-cv2.GaussianBlur(c,(0,0),2.2).astype(np.float32)*.5,0,255)
G=np.random.default_rng(2).normal(0,1,(801,432)).astype(np.float32);G=cv2.GaussianBlur(cv2.resize(G,(864,1602)),(0,0),.8)      # лёгкая бумажная фактура, как у автора
cv2.imwrite('bg/p6.png',card(np.clip(c+G[...,None]*7,0,255),.35,0,.62,.84))
for n,p in P.items():cv2.imwrite(f'bg/{n}.png',R*(1-M)+cv2.resize(p,(1080,1920),interpolation=cv2.INTER_LANCZOS4)*M)
b=[cv2.imread(f'bg/{n}.png') for n in('p1','p5','p6')]
cv2.imwrite('rf/z.jpg',np.hstack([cv2.resize(b[0][:500],(520,241*1)),cv2.resize(b[1][:500],(520,241))]))
cv2.imwrite('rf/z6.jpg',np.hstack([cv2.resize(b[1],(620,1102),interpolation=3),cv2.resize(b[2],(620,1102),interpolation=3),b[2][640:1742,90:660]]))
