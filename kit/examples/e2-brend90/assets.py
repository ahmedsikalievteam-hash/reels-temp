import cv2,numpy as np,torch,sys,random
sys.path.insert(0,"/home/claude/edit/e2")
import freetype as FT
torch.set_num_threads(4)
from torch.jit._serialization import load as jload
lama=jload('/home/claude/models/big-lama.pt',map_location='cpu').eval()
def inp(im,mask):
    h,w=im.shape[:2];H=(h+7)//8*8;W=(w+7)//8*8
    p=cv2.copyMakeBorder(im,0,H-h,0,W-w,cv2.BORDER_REFLECT);q=cv2.copyMakeBorder(mask,0,H-h,0,W-w,cv2.BORDER_CONSTANT)
    with torch.no_grad():o=lama(torch.from_numpy(p[...,::-1].copy()).permute(2,0,1)[None].float()/255,(torch.from_numpy(q)[None,None]>0).float())
    o=(o[0].permute(1,2,0).numpy()*255).clip(0,255).astype(np.uint8)[:h,:w,::-1];r=im.copy();r[mask>0]=o[mask>0];return r
m=cv2.imread("img/cards_med.png")
L=[("Океан",206,421,(290,322,326,354),(62,28,8)),("Озеро",434,649,(300,554,342,591),(158,92,8)),("Пруд",665,867,(292,788,345,824),(38,84,42)),("Лужа",885,1087,(288,985,350,1022),(38,84,42))]
import json
def txt(s,h,wg=650):
    F=FT.Face("gf/TikTok.ttf");F.set_var_design_coords([{'opsz':28,'wdth':100,'wght':wg,'slnt':0}[a.tag] for a in F.get_variation_info().axes]);F.set_char_size(int(h*64))
    im=np.zeros((int(h*1.5),int(h*len(s))),np.uint8);x=2
    for c in s:
        F.load_char(c,FT.FT_LOAD_NO_HINTING|FT.FT_LOAD_RENDER);b=F.glyph.bitmap;a=np.array(b.buffer,np.uint8).reshape(b.rows,b.pitch)[:,:b.width];y=int(h*1.1)-F.glyph.bitmap_top;X=int(x+F.glyph.bitmap_left);im[y:y+b.rows,X:X+b.width]=np.maximum(im[y:y+b.rows,X:X+b.width],a);x+=F.glyph.advance.x/64
    ys,xs=np.where(im>20);return im[ys.min():ys.max()+1,xs.min():xs.max()+1]
for n,(name,y0,y1,b,col) in enumerate(L):
    c=m[y0:y1,46:368].copy();h,w=c.shape[:2]
    if n==1:
        k=32;c[:k,w//2:]=c[:k,:w-w//2][:,::-1]
    M=np.zeros((h,w),np.uint8);M[b[1]-y0:b[3]-y0,b[0]-46:b[2]-46]=255
    if n!=1:M[4:42,120:204]=255
    else:M[:14,128:194]=255;M[k-3:k+4,w//2:]=255
    c=inp(c,M);c=cv2.resize(c,None,fx=2,fy=2,interpolation=cv2.INTER_LANCZOS4)
    t=txt(name,66);th,tw=t.shape;pw,ph=tw+52,86;x=(w*2-pw)//2;y=8
    pl=np.zeros((h*2,w*2),np.uint8);r=20;cv2.rectangle(pl,(x+r,y),(x+pw-r,y+ph),255,-1);cv2.rectangle(pl,(x,y+r),(x+pw,y+ph-r),255,-1)
    for cx in(x+r,x+pw-r):
        for cy in(y+r,y+ph-r):cv2.circle(pl,(cx,cy),r,255,-1,cv2.LINE_AA)
    a=pl[...,None]/255.;c=(c*(1-a)+np.array(col)*a)
    tx=x+(pw-tw)//2;ty=y+(ph-th)//2+1;a=t[...,None]/255.;c[ty:ty+th,tx:tx+tw]=c[ty:ty+th,tx:tx+tw]*(1-a)+255*a
    cv2.imwrite(f"img/card{n}.png",c.astype(np.uint8))
p=cv2.imread("img/men_med.png")
# портреты: 40+44/1.6=68..326 и 40+565/1.6=393..652; y 120+(542-519)/1.6=135..393
a=p[136:391,69:325].copy();b=p[136:391,395:651].copy()
M=np.zeros(b.shape[:2],np.uint8);cv2.circle(M,(631-395,367-136),50,255,-1);b=inp(b,M)
for q,z in zip("ab",(a,b)):cv2.imwrite(f"img/man_{q}.png",cv2.resize(z,None,fx=1.5,fy=1.5,interpolation=cv2.INTER_LANCZOS4))
# толпа: рисованные мужские бюсты рядами
random.seed(7);S=3;N=400*S;c=np.zeros((N,N,3),np.uint8);c[:]=(120,96,70)
skin=[(150,185,225),(120,160,205),(90,130,180),(70,100,150),(165,195,235)];hair=[(20,22,28),(30,38,55),(45,60,85),(60,62,66),(15,15,18)];coat=[(92,58,34),(60,60,64),(70,92,46),(48,52,120),(120,90,60),(40,40,44),(96,110,122),(150,130,104),(44,78,130)]
rows=11
for r in range(rows):
    z=.62+.75*r/(rows-1);R=int(17*S*z);y=int((14+36*r*(.75+.35*r/rows))*S);step=int(R*2.75);off=(step//2 if r%2 else 0)-R
    x=off
    while x<N+R:
        X=x+random.randint(-R//5,R//5);Y=y+random.randint(-R//5,R//5);s=random.choice(skin);hc=random.choice(hair);cc=random.choice(coat)
        cv2.ellipse(c,(X,Y+int(R*3.0)),(int(R*1.75),int(R*1.9)),0,180,360,tuple(int(v*.6) for v in cc),-1,cv2.LINE_AA)
        cv2.ellipse(c,(X,Y+int(R*3.05)),(int(R*1.66),int(R*1.82)),0,180,360,cc,-1,cv2.LINE_AA);cv2.rectangle(c,(X-int(R*1.66),Y+int(R*3.0)),(X+int(R*1.66),Y+int(R*7)),cc,-1)
        cv2.fillPoly(c,[np.array([[X-int(R*.45),Y+int(R*1.2)],[X+int(R*.45),Y+int(R*1.2)],[X,Y+int(R*2.1)]])],(235,235,235),cv2.LINE_AA)
        cv2.rectangle(c,(X-int(R*.38),Y+int(R*.6)),(X+int(R*.38),Y+int(R*1.35)),tuple(int(v*.82) for v in s),-1)
        cv2.ellipse(c,(X,Y),(int(R*.86),int(R*1.06)),0,0,360,s,-1,cv2.LINE_AA)
        if random.random()<.5:cv2.ellipse(c,(X,Y+int(R*.42)),(int(R*.84),int(R*.68)),0,8,172,hc,-1,cv2.LINE_AA)
        cv2.ellipse(c,(X,Y-int(R*.38)),(int(R*.9),int(R*.8)),0,180,360,hc,-1,cv2.LINE_AA)
        x+=step
cv2.imwrite("img/crowd.png",cv2.resize(c,(400,400),interpolation=cv2.INTER_AREA))
z=[cv2.resize(cv2.imread(f"img/{f}.png"),(400,270 if 'card' in f else 400)) for f in("card0","card1","card2","card3","man_a","man_b","crowd")]
cv2.imwrite("as.png",np.vstack([np.hstack(z[:4]),np.hstack(z[4:]+[np.zeros_like(z[4])])]))
