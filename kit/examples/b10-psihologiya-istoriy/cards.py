# рукописные листочки: бумага в линейку, фиолетовый маркер, белый пунктирный овал. Координаты — масштаб 720
import numpy as np,cv2,math
from functools import lru_cache
from PIL import Image,ImageDraw,ImageFont,ImageFilter
S=1.5; Q=2; U=S*Q; MK=(74,14,70); HF="gf/PlaypenSans.ttf"
@lru_cache(None)
def fnt(sz): return ImageFont.truetype(HF,int(round(sz*U)))
def paper(w,h,seed=1,step=46):
    r=np.random.default_rng(seed); W,H=round(w*S),round(h*S); y,x=np.mgrid[0:H,0:W].astype(np.float32)
    g=1.03-.05*(x/W)-.045*(y/H); b=np.float32((210,206,194))[None,None]*g[...,None]; b+=cv2.GaussianBlur(r.normal(0,1,(H,W)).astype(np.float32),(0,0),1.2)[...,None]*3.0
    im=b.copy(); k=.008
    for t in np.arange(24,h+20,step):
        yy=(t+k*(x/S-w/2))*S; a=np.clip(1.15-abs(y-yy),0,1)[...,None]*.5; im=im*(1-a)+np.float32((128,136,146))*a
    return np.clip(im,0,255).astype(np.uint8)
def hw(d,t,x,y,sz,seed=0,al="l"):
    """надпись от руки: буквы чуть гуляют; y — базовая линия"""
    mx=(d._image.width/U-x-24) if al=="l" else 2*min(x,d._image.width/U-x)-40
    ww=sum(fnt(sz).getlength(c)/U for c in t)*.965
    if ww>mx: sz=round(sz*mx/ww,1)
    r=np.random.default_rng(seed+len(t)); ws=[fnt(sz).getlength(c)/U for c in t]; tot=sum(ws)*.965; x0=x if al=="l" else x-tot/2; X=x0
    for c,w in zip(t,ws):
        if c!=" ":
            f=fnt(round(sz*(1+r.uniform(-.035,.035)),1)); g=Image.new("L",(int((w+30)*U),int(sz*2.4*U)),0); ImageDraw.Draw(g).text((15*U,sz*1.5*U),c,font=f,fill=255,anchor="ls",stroke_width=int(.25*U),stroke_fill=255)
            g=g.rotate(r.uniform(-2.6,2.6),resample=Image.BICUBIC,center=(int((15+w/2)*U),int(sz*1.2*U))); d._image.paste(MK,(int((X-15)*U),int((y-sz*1.5+r.uniform(-1.3,1.3))*U)),g)
        X+=w*.965
    return x0,y-sz*.8,X,y+sz*.25
def stroke(d,P,wd=4.2,seed=3):
    r=np.random.default_rng(seed); P=np.float32(P); T=[P[0]]
    for a,b in zip(P[:-1],P[1:]):
        n=max(2,int(np.hypot(*(b-a))/5)); T+=[a+(b-a)*i/n for i in range(1,n+1)]
    T=np.float32(T); w=cv2.GaussianBlur(np.cumsum(r.normal(0,.28,T.shape),0).astype(np.float32),(1,9),0); T=T+w-w.mean(0)
    L=[(float(a*U),float(b*U)) for a,b in T]; d.line(L,fill=MK+(255,),width=int(wd*U),joint="curve")
    for p in (L[0],L[-1]): q=wd*U/2; d.ellipse((p[0]-q,p[1]-q,p[0]+q,p[1]+q),fill=MK+(255,))
def ell(cx,cy,rx,ry,a0=-1.9,a1=4.6,n=60): return [(cx+rx*math.cos(a),cy+ry*math.sin(a)) for a in np.linspace(a0,a1,n)]
def arrow(d,x,y,l=34,seed=1): stroke(d,[(x,y),(x+l,y-1)],4,seed); stroke(d,[(x+l-11,y-10),(x+l,y-1),(x+l-10,y+9)],4,seed+1)
def dash(d,cx,cy,rx,ry):
    N=max(14,int((rx+ry)/8.5)); 
    for i in range(N):
        a=2*math.pi*i/N; b=a+2*math.pi/N*.56; P=[((cx+rx*math.cos(t))*U,(cy+ry*math.sin(t))*U) for t in np.linspace(a,b,8)]; d.line(P,fill=(255,255,255,255),width=int(6.5*U))
class Card:
    """els: (кадр появления, сколько кадров пишется, функция рисования)"""
    def __init__(s,w,h,els,seed=1,step=46): s.w,s.h,s.els=w,h,els; s.pap=paper(w,h,seed,step); s.L=None
    def prep(s):
        s.L=[]
        for n0,dur,fn in s.els:
            im=Image.new("RGBA",(round(s.w*U),round(s.h*U)),MK+(0,)); d=ImageDraw.Draw(im); d._image=im
            fn(d); a=np.array(im.resize((round(s.w*S),round(s.h*S)),Image.LANCZOS)).astype(np.float32); m=np.where(a[...,3].max(0)>20)[0]; s.L.append((n0,dur,a,(m[0],m[-1]) if len(m) else (0,1)))
        return s
    def at(s,n):
        if s.L is None: s.prep()
        o=s.pap.astype(np.float32).copy()
        for n0,dur,a,(x0,x1) in s.L:
            if n<n0: continue
            al=a[...,3:4]/255
            if dur and n<n0+dur:
                e=x0+(x1-x0+24)*(n-n0+1)/dur; al=al*np.clip((e-np.arange(a.shape[1]))/14,0,1)[None,:,None]
            o=o*(1-al)+a[...,:3]*al
        return np.clip(o,0,255).astype(np.uint8)[...,::-1]
