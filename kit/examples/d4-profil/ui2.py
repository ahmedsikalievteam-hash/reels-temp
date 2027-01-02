# графика референса по замерам: координаты 720×1280 как у автора, вывод ×1,5
import numpy as np,cv2
from PIL import Image,ImageDraw,ImageFont,ImageFilter
Q=3;W,H=720,660;K='/home/claude/reels-temp/kit/fonts/';B='/home/user/moy-blog/brand/foto/'
AV=B+'avatar/2027-01-01-avatar-1-studiya-svet-v1.0.jpg';EMO='/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf'
def ft(s,w):
    t=ImageFont.truetype(K+'inter-var-opsz.ttf',int(round(s*Q)));t.set_variation_by_axes([({b'Weight':w}.get(a['name'],min(max(s,a['minimum']),a['maximum']))) for a in t.get_variation_axes()]);return t
def tx(im,x,base,t,s,w,fill,width=None,tr=0,mid=False):
    """база строки; width — ширина, измеренная у автора для той же длины: из неё трекинг"""
    f=ft(s,w);d=ImageDraw.Draw(im);tr*=Q;L=sum(f.getlength(c)+tr for c in t)-tr;X=x*Q-(L/2 if mid else 0)
    for c in t:
        if ord(c)>0x1f000:
            e=Image.new('RGBA',(136,136),(0,0,0,0));ImageDraw.Draw(e).text((0,0),c,font=ImageFont.truetype(EMO,109),embedded_color=True);n=int(f.size*1.0);e=e.resize((n,n),Image.LANCZOS);im.paste(e,(int(X),int(base*Q-n*.84)),e);X+=n
        else:d.text((X,base*Q),c,font=f,fill=fill,anchor='ls');X+=f.getlength(c)+tr
    return L/Q
def circ(im,p,cx,cy,r,box=None):
    p=Image.open(p).convert('RGB') if isinstance(p,str) else p
    if box:p=p.crop(box)
    s=int(2*r*Q);p=p.resize((s,s),Image.LANCZOS);m=Image.new('L',(s*2,s*2),0);ImageDraw.Draw(m).ellipse((0,0,2*s-1,2*s-1),fill=255);im.paste(p,(int((cx-r)*Q),int((cy-r)*Q)),m.resize((s,s),Image.LANCZOS))
WT=(252,252,254);R=lambda *v:tuple(int(round(x*Q)) for x in v)
TAGLINE="Ахмед | маркетинг, ИИ, продажи"
BIO=["маркетинг и продажи экспертам и бизнесу","вытащил 2 млн $ из соцсетей, 100+ проектов","напиши «БЛОГ» в директ, отправлю тест 🏆","t.me/sikaliev"]
def profile(av=True,name=True,l=4,hl=3):
    im=Image.new('RGB',(W*Q,H*Q),(0,0,0));d=ImageDraw.Draw(im)
    if av:circ(im,AV,130,244,54.5,(70,40,730,700))
    else:
        d.ellipse(R(75.5,189.5,184.5,298.5),fill=(98,98,101));m=Image.new('L',im.size,0);e=ImageDraw.Draw(m);e.ellipse(R(112,211,148,247),fill=255);e.ellipse(R(94,254,166,330),fill=255);c=Image.new('L',im.size,0);ImageDraw.Draw(c).ellipse(R(75.5,189.5,184.5,298.5),fill=255);im.paste((214,214,216),(0,0),Image.composite(m,Image.new('L',im.size,0),c))
    tx(im,209.5,227.5,"sikalievv",28.5,680,WT,tr=-.75)
    if name:tx(im,209.5,252,TAGLINE,20.8,600,WT,tr=-.42)
    else:tx(im,209.5,252,"имя | позиционирование",20.5,300,(228,228,230),tr=-.3)
    for x,t in((211,"158 posts"),(334,"7.5K followers")):tx(im,x,306,t,23,300,(246,246,248),tr=-1.25)
    G=(178,178,182)
    if l==0:
        for i,t in enumerate(("1 - Чем вы полезны","2 - Ваши результаты","3 - CTA","4 - Как с вами связаться")):tx(im,81,343.3+i*27.4,t,16,300,G if i<3 else (104,110,196),tr=-.5)
    else:
        Y=(344.5,369,394,418.5,443)
        tx(im,81,Y[0],"Entrepreneur",17,350,(128,128,132),tr=-.28)
        for i in range(4):
            if i<l:tx(im,81,Y[i+1],BIO[i],17.2,350,(238,238,240) if i<3 else (122,132,222),tr=-.3)
        PH=("2 - Ваши результаты","3 - CTA","4 - Как с вами связаться")
        for i in range(3):   # ещё не заполненные подсказки автора
            if l<=i+1 and l<4:
                y=343.3+(i+1)*27.4+20;tx(im,81,y,PH[i],16,300,G if i<2 else (104,110,196),tr=-.5)
    d.rounded_rectangle(R(73,463.5,314,497),6*Q,fill=(29,63,172));d.rounded_rectangle(R(325,463.5,566.5,497),6*Q,fill=(33,41,46))
    tx(im,193,486.5,"Follow",17.5,600,WT,tr=-.2,mid=True);tx(im,445,485,"Message",17.5,600,WT,tr=-.2,mid=True)
    C=(111,208.5,311)
    for i,cx in enumerate(C):
        if i<hl:
            d.ellipse(R(cx-39.5,559-39.5,cx+39.5,559+39.5),outline=(112,113,122),width=int(3*Q))
            if i==0:circ(im,B+'2026-11-29-gory-govorit.jpg',cx,559,31.5,(190,440,630,880))
            elif i==1:circ(im,Image.open('/home/claude/edit/d4/g/01a29e51-2f62-7012-bbf6-d9a17669cace.jpg').convert('RGB') if 0 else kv(),cx,559,31.5)
            else:circ(im,Image.open('site/s00.png').convert('RGB').crop((40,900,1130,1990)).crop((0,0,1000,1000)) if 0 else pr(),cx,559,31.5)
            tx(im,cx,621,("Кто вы?","Кейсы","Продукт")[i],18.6,400,WT,tr=-.3,mid=True)
        else:
            d.ellipse(R(cx-36,559-36,cx+36,559+36),fill=(2,0,48),outline=(52,48,96),width=int(1.2*Q));tx(im,cx,559+4.8-(0,-1,1.2)[i],("КТО ВЫ?","КЕЙСЫ","ПРОДУКТ")[i],13.4,400,(240,240,244),tr=-.3,mid=True)
    return np.asarray(im.resize((1080,990),Image.LANCZOS))[...,::-1].astype(np.float32)
def kv():
    return Image.open('kejs.png').convert('RGB')
def pr():
    return Image.open('site/long.png').convert('RGB').crop((180,300,990,1110)) 
# ---- пирамида
G80=[((360,188),(360,188),(428,277),(292,277)),((291,282),(430,282),(476,343),(244,343)),((240,348),(480,348),(526,409),(194,409)),((189,414),(532,414),(576,476),(143,476)),((137,481),(584,481),(627,542),(93,542))]
A100=[((370,209),(370,209),(432,288),(308,288)),((307,293),(434,293),(480,356),(260,356)),((258,360),(484,360),(530,424),(210,424)),((207,429),(535,429),(581,493),(158,493)),((155,498),(586,498),(631,562),(108,562))]
COL=[None,((33,166,225),(6,128,185)),((52,108,239),(30,85,198)),((94,92,224),(65,64,183)),((118,73,207),(91,52,173))]   # RGB верх/низ
N2=4
def shape(P,r=6):
    a=Image.new('L',(W*N2,H*N2),0);ImageDraw.Draw(a).polygon([(x*N2,y*N2) for x,y in P],fill=255);a=(np.asarray(a)>127).astype(np.uint8);k=cv2.distanceTransform(a,cv2.DIST_L2,5);a=(k>r*N2*.55).astype(np.uint8);k=cv2.distanceTransform(1-a,cv2.DIST_L2,5);return (k<r*N2*.55).astype(np.uint8)
def down(a):return cv2.resize(a,(1080,990),interpolation=cv2.INTER_AREA)
_c={}
def parts_(full):
    if full in _c:return _c[full]
    o=[]
    for i,P in enumerate(A100 if full else G80):
        m=shape(P,7);di=cv2.distanceTransform(m,cv2.DIST_L2,5)/N2;y=np.arange(H*N2)/N2;y0,y1=P[0][1],P[2][1];u=np.clip((y-y0)/(y1-y0),0,1)[:,None]
        o.append((down(m.astype(np.float32)),down(np.where(m>0,np.clip(1.9-di,0,1),0).astype(np.float32)),down(np.where(m>0,np.exp(-di/3.2),0).astype(np.float32)),down(np.broadcast_to(u.astype(np.float32),m.shape).copy())))
    _c[full]=o;return o
def pct(im,cx,cy,n,cap,col,wp):
    s=cap/.727;f=ft(s,790);g=ft(s*wp,790);a=f.getlength(n)/Q;b=g.getlength('%')/Q;x=cx-(a+b+s*.03)/2;y=cy+cap/2;d=ImageDraw.Draw(im);d.text((x*Q,y*Q),n,font=f,fill=col,anchor='ls');d.text(((x+a+s*.03)*Q,y*Q),'%',font=g,fill=col,anchor='ls')
def pyramid(n,full=False):
    o=np.zeros((990,1080,3),np.float32)
    for i,(m,rim,soft,u) in enumerate(parts_(full)):
        m,rim,soft,u=[q[...,None] for q in(m,rim,soft,u)];lv=5-i
        if full:
            a=np.array((20,170,252),np.float32);b=np.array((0,96,241),np.float32);k=u**.75;c=a*(1-k)+b*k;c=c*(1-soft*.55)+np.array((70,215,255))*soft*.55;c=c*(1-rim*.75)+np.array((120,236,255))*rim*.75
        elif lv<=n:a,b=COL[i];c=np.array(a)*(1-u)+np.array(b)*u;t=np.clip(1-u*9,0,1);c=c*(1-t*.35)+255*t*.35*np.array((.75,.75,1));c=c*(1-rim*.35)+np.array((205,200,235))*rim*.35
        else:c=np.array((11,9,10))*np.ones_like(m);c=c*(1-rim)+np.array((92,84,88))*rim
        o=o*(1-m)+c*m
    if full:g=cv2.GaussianBlur(o,(0,0),15);o=np.maximum(o,g*.55)
    im=Image.fromarray(o.clip(0,255).astype(np.uint8)).resize((W*Q,H*Q),Image.LANCZOS)
    if full:
        t=Image.new('RGB',im.size,0);pct(t,371,416,'100',58,(255,255,255),.72);g=np.asarray(t.filter(ImageFilter.GaussianBlur(9)),np.float32)*np.array((.25,.75,1));im=Image.fromarray(np.clip(np.asarray(im,np.float32)+g*.8,0,255).astype(np.uint8));pct(im,371,416,'100',58,(247,250,252),.72)
    else:
        for i in range(1,5):
            lv=5-i
            if lv<=n:P=G80[i];pct(im,360,(P[0][1]+P[2][1])/2,str(lv*20),24,((224,248,254),(226,238,254),(232,233,254),(243,233,253))[i-1],.66)
    return np.asarray(im.resize((1080,990),Image.LANCZOS))[...,::-1].astype(np.float32)
def warp(a,k,dx,dy):return cv2.warpAffine(a,np.float32([[k,0,dx*1.5],[0,k,dy*1.5]]),(1080,990),flags=cv2.INTER_AREA if k<1 else cv2.INTER_LINEAR)
def pyr(n,full=False,late=False):
    a=pyramid(n,full)
    if full:return a
    if late:return warp(a,1,11,24)
    return a if n==4 or late is None else warp(a,.897,370.5-360*.897,530-542*.897)
if __name__=="__main__":
    F=np.load('/tmp/ref4.npy',mmap_mode='r');g=lambda f:cv2.resize(np.asarray(F[f])[:660],(1080,990),interpolation=cv2.INTER_CUBIC)
    T=[(g(8),profile(False,False,0,0)),(g(320),profile(True,True,1,0)),(g(600),profile()),(g(150),pyr(0)),(g(862),pyr(4)),(g(1120),pyr(4,late=True))]
    cv2.imwrite('uicmp.jpg',np.vstack([np.hstack([x[250:,:] if 0 else x[240:960] for x in r]) for r in zip(*T)])[::2,::2],[1,93])
