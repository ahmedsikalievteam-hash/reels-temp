# карточка с суммой и графиком + свои ролики с просмотрами — как в референсе @jun_yuh
# График условный (накопленный итог), без логотипа сервиса. Сумма и подписчики — со слов Ахмеда в ролике.
import cv2,numpy as np
from functools import lru_cache
from PIL import Image,ImageDraw,ImageFont
S=1.5; Q=3; U=S*Q; FD="/home/claude/fonts/"
def F(n,sz): return ImageFont.truetype(FD+n,int(round(sz*U)))
B7,R4="c_golos-text700.ttf","arimo400.ttf"
def rgb(im,w,h): return np.array(im.convert("RGB").resize((round(w*S),round(h*S)),Image.LANCZOS))[...,::-1].copy()
class Chart:
    w,h=336,300
    def __init__(s,n0,n1,n2): s.n0,s.n1,s.n2=n0,n1,n2   # появление, начало и конец счёта
    @lru_cache(400)
    def draw(s,k):
        w,h=s.w,s.h; im=Image.new("RGB",(int(w*U),int(h*U)),(253,253,253)); d=ImageDraw.Draw(im)
        def r(*a): return tuple(int(v*U) for v in a)
        g=(122,122,122); T="Заработано на блоге"
        d.rounded_rectangle(r(14,12,w-14,h+30),radius=int(18*U),fill=(243,242,242),outline=(228,232,232),width=int(1.2*U))
        d.ellipse(r(38,31,54,47),outline=g,width=int(1.5*U)); d.line(r(46,38.5,46,43.5),fill=g,width=int(1.7*U)); d.line(r(46,34.6,46,36.1),fill=g,width=int(1.7*U))
        d.text(r(60,39),T,font=F(R4,17),fill=g,anchor="lm"); x=60+F(R4,17).getlength(T)/U+12; d.line(r(x,33.5,x+5.5,39,x,44.5),fill=g,width=int(1.7*U),joint="curve")
        e=1-(1-k)**3; v=13000000 if k>=1 else int(round(13000000*e/50000)*50000); t=f"{v:,}".replace(","," ")+" ₽"; f=F(B7,42); X=36
        for c in t:
            g_=F("Montserrat-700.ttf",39) if c=="₽" else f; d.text((X*U,84*U),c,font=g_,fill=(12,12,12),anchor="lm"); X+=g_.getlength(c)/U-(5 if c==" " else 1.6)
        d.rounded_rectangle(r(37,110,203,138),radius=int(14.5*U),fill=(246,245,245),outline=(226,226,226),width=int(1.2*U)); d.text(r(120,124),"7 тыс. подписчиков",font=F(B7,15.5),fill=(24,24,24),anchor="mm")
        a=np.linspace(0,1,260); sg=lambda c,q:1/(1+np.exp(-(a-c)*q)); pk=lambda c,w_,h_:h_*np.exp(-((a-c)/w_)**2); y=.10+pk(.06,.05,.05)+pk(.20,.06,.16)+pk(.33,.05,.05)+pk(.46,.06,.24)+pk(.57,.028,.34)+pk(.68,.03,.62)+pk(.79,.03,.44)+pk(.90,.035,.86)+pk(1.0,.05,.40); y=y/y.max()   # пики, как у автора
        x0,x1,yb,yt=38,w-38,256,172; m=max(2,int(260*(.12+.88*e))); P=[((x0+(x1-x0)*p)*U,(yb-(yb-yt)*q-2)*U) for p,q in zip(a[:m],y[:m])]
        d.polygon(P+[(P[-1][0],yb*U),(x0*U,yb*U)],fill=(146,183,151)); d.line(P,fill=(47,122,67),width=int(3*U),joint="curve"); d.line(r(x0,yb,x1,yb),fill=(120,120,120),width=int(1.5*U))
        for i in range(8):
            x=x0+(x1-x0)*(i+.55)/7.6; d.line(r(x,yb,x,yb+6),fill=(120,120,120),width=int(1.4*U))
        return rgb(im,w,h)
    def at(s,n): return s.draw(round(min(1,max(0,(n-s.n1)/(s.n2-s.n1))),3))
class Pic:
    """картинка-плитка первого кадра; win — окно (x0,y0,x1) в долях оригинала, высота по пропорции плитки"""
    def __init__(s,f,w,h,win):
        s.w,s.h=w,h; i=cv2.imread("pin/"+f); H,W=i.shape[:2]; x0,y0,x1=win[0]*W,win[1]*H,win[2]*W; ht=(x1-x0)*h/w; assert y0+ht<=H+1,(f,(H-ht)/H); c=i[int(y0):int(y0+ht),int(x0):int(x1)]; s.im=cv2.resize(c,(round(w*S),round(h*S)),interpolation=cv2.INTER_AREA)
    def at(s,n): return s.im
class Reel:
    """обложка своего ролика с настоящими просмотрами (ChatPlace, 01.01.2027)"""
    def __init__(s,f,v,w=130):
        s.w,s.h=w,round(w*16/9); i=cv2.imread("pin/mine/"+f); H,W=i.shape[:2]; t=w/s.h
        if W/H>t: k=int(H*t); i=i[:,(W-k)//2:(W-k)//2+k]
        else: k=int(W/t); i=i[(H-k)//2:(H-k)//2+k]
        a,b=round(w*U),round(s.h*U); i=cv2.resize(i,(a,b),interpolation=cv2.INTER_AREA if i.shape[1]>a else cv2.INTER_CUBIC).astype(np.float32)
        g=np.clip((np.arange(b)/b-.74)/.26,0,1)**1.3; i*=(1-.62*g)[:,None,None]
        im=Image.fromarray(i.astype(np.uint8)[...,::-1]); d=ImageDraw.Draw(im); y=s.h-15; wh=(255,255,255)
        def r(*q): return tuple(int(z*U) for z in q)
        d.arc(r(8,y-7,26,y+11),205,335,fill=wh,width=int(1.8*U)); d.arc(r(8,y-11,26,y+7),25,155,fill=wh,width=int(1.8*U)); d.ellipse(r(14.2,y-4.8,19.8,y+.8),fill=wh)
        d.text(r(31,y-2),v,font=F(B7,16.5),fill=wh,anchor="lm"); s.im=rgb(im,w,s.h)
    def at(s,n): return s.im

class Page:
    """настоящий экран диагностики «БЛОГ»: вопросы сменяют друг друга"""
    def __init__(s,w,h,seq):
        s.w,s.h,s.seq=w,h,[]
        for n,f in seq:
            i=cv2.imread("rf/"+f); k=w*S/i.shape[1]; i=cv2.resize(i,None,fx=k,fy=k,interpolation=cv2.INTER_AREA)[:round(h*S)]; s.seq.append((n,i[:, :round(w*S)]))
    def at(s,n): return [i for m,i in s.seq if n>=m or m==s.seq[0][0]][-1]
