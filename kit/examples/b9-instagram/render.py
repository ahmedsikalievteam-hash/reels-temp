# b9 «Инстаграм с нуля» (текст @aymen_berrahma, стиль @jun_yuh). Координаты — масштаб 720, вывод 1080×1920, 30 к/с
import json,sys,subprocess,numpy as np,cv2
cv2.setNumThreads(1)
from functools import lru_cache
from scipy.ndimage import gaussian_filter1d
sys.path.insert(0,"/home/claude/reels-temp/tools"); import hbr
from cards import *
W,H=1080,1920; BD="/home/claude/fonts/Montserrat-500.ttf"; LB="/home/claude/fonts/Montserrat-700.ttf"
K=json.load(open("cuts.json"))["frames"]; SRC=[f for a,b in K for f in range(a,b)]; NF=len(SRC); J=[0]+[int(x) for x in np.cumsum([b-a for a,b in K])]
WD=json.load(open("fw.json")); IP={int(k):np.float32(v).reshape(2,3) for k,v in json.load(open("ipad.json")).items()}
def ws(i):
    f=int(round((WD[i]["s"]-.03)*30)) if i else 0; q=[j for j in J if 0<abs(f-j)<=4]; return q[0] if q else f
exec(open("scene.py").read())
HK=next(j for j,(a,b) in zip(J,K) if a>480)   # конец сцены с айпадом
# ---- камера: человек целиком, кадр опущен под карточки; на стыках нос стоит на месте
T=np.load("trk.npy"); _t={int(r[0]):r for r in T}; NX=np.array([720-_t[f][1] for f in SRC]); NY=np.array([_t[f][2] for f in SRC]); CAPT=np.array([_t[f][5] for f in SRC])
Z=np.full(NF,1.05); SH=np.where(np.arange(NF)<HK,222.,162.); CX=np.zeros(NF); CY=np.zeros(NF)
for a,b in ((0,HK),(HK,NF)):
    ed=[j for j in J if a<j<b]; m=b-a
    for q,A in ((CX,NX),(CY,NY)):
        v=A[a:b].copy()*Z[a:b]; off=np.zeros(m)
        for e in ed:
            i=e-a; d=v[i]-v[i-1]
            L=min(22,min([abs(x-e) for x in ed+[a,b] if x!=e])); w=.5+.5*np.cos(np.pi*np.arange(L)/L)
            off[i:i+L]-=d/2*w; off[i-L:i]+=d/2*w[::-1]
        q[a:b]=off
    CX[a:b]+=360-360*Z[a:b]; CY[a:b]+=SH[a:b]
CX=np.clip(CX,720*(1-Z),0)
# кепка не касается карточки: где она выше — кадр плавно ниже
from scipy.ndimage import maximum_filter1d
_d=np.maximum(0,np.where(np.arange(NF)<HK,294,346)-(CAPT*Z+CY)); _d[CAPT<30]=0; _m=np.zeros(NF)
for a,b in ((0,HK),(HK,NF)): _m[a:b]=gaussian_filter1d(maximum_filter1d(_d[a:b],31,mode="nearest"),9,mode="nearest")
CY+=_m
yy,xx=np.mgrid[0:H,0:W].astype(np.float32); _r=np.sqrt(((xx/S-360)/580)**2+((yy/S-640)/900)**2); VG3=np.repeat((1-.30*np.clip(_r-.45,0,1)**1.5)[...,None].astype(np.float32),3,2)
_t0=np.clip((yy/S-60)/330,0,1); VG3=(VG3*(1-.17*(1-_t0*_t0*(3-2*_t0)))[...,None]).astype(np.float32)   # верх чуть темнее: белые слова над головой читаются
NZ=np.repeat(np.random.default_rng(1).normal(0,1.3,(H+64,W+64,1)).round().astype(np.int16),3,2)
def crv(p):
    from scipy.interpolate import PchipInterpolator
    a=np.array(p); return np.clip(PchipInterpolator(a[:,0],a[:,1])(np.arange(256)/255)*255,0,255)
LT=[np.stack([crv(c) for c in v],1).round().astype(np.uint8)[None] for v in (
 [((0,.02),(.12,.085),(.35,.32),(.6,.60),(.85,.84),(1,.96)),((0,.015),(.12,.08),(.35,.33),(.6,.62),(.85,.86),(1,.97)),((0,.01),(.12,.075),(.35,.345),(.6,.64),(.85,.875),(1,.98))],   # айпад: снято темнее
 [((0,.02),(.12,.085),(.35,.30),(.6,.57),(.85,.80),(1,.95)),((0,.015),(.12,.08),(.35,.31),(.6,.59),(.85,.82),(1,.965)),((0,.01),(.12,.073),(.35,.32),(.6,.615),(.85,.84),(1,.975))])]
cap=cv2.VideoCapture("B.mp4"); _p=[-9]
def rd(s):
    if s!=_p[0]+1: cap.set(1,s)
    f=cap.read()[1]; _p[0]=s; return cv2.flip(f,1)
POL=np.float32([(100,690),(292,668),(302,760),(306,840),(318,1000),(338,1112),(152,1158),(138,1100)])
BEZ=np.float32([(0,1191),(720,1014),(720,1280),(0,1280)])   # ниже — корпус айпада
def hide(f,s):
    """чужие ники и аватарки — мимо глаз; синие кнопки «Подписаться» и пальцы не трогаем"""
    A=IP[s]; P=POL@A[:,:2].T+A[:,2]; x0,y0=np.floor(P.min(0)).astype(int)-8; x1,y1=np.ceil(P.max(0)).astype(int)+8; r=f[y0:y1,x0:x1]; m=np.zeros(r.shape[:2],np.float32); cv2.fillPoly(m,[np.int32((P-[x0,y0])*16)],1.,cv2.LINE_AA,4)
    q=r.astype(np.int16); bl=((q[...,0]-q[...,2]>45)&(q[...,0]>120)).astype(np.uint8); bl=cv2.morphologyEx(bl,cv2.MORPH_OPEN,np.ones((5,9),np.uint8)); bl=cv2.morphologyEx(bl,cv2.MORPH_CLOSE,np.ones((15,31),np.uint8)); bl=cv2.dilate(bl,np.ones((5,5),np.uint8))
    _n,_l,_s,_=cv2.connectedComponentsWithStats(bl); bl=np.isin(_l,[j for j in range(1,_n) if _s[j,2]>=46 and _s[j,0]+x0>150]).astype(np.uint8)   # синие кнопки широкие; синяя аватарка — кружок, её размываем
    # пальцы — только крупное пятно кожи, которое тянется от левого края кадра; отдельные кружки-аватарки сюда не попадают
    G=f[max(0,y0-60):y1,0:x1].astype(np.int16); s0=((G[...,2]-G[...,0]>26)&(G[...,2]>90)&(G[...,2]<252)&(G[...,2]-G[...,1]<82)).astype(np.uint8); gy=cv2.GaussianBlur(G.astype(np.float32).mean(2),(0,0),1.0); sd=np.sqrt(np.maximum(cv2.blur(gy*gy,(9,9))-cv2.blur(gy,(9,9))**2,0)); full=cv2.morphologyEx(s0,cv2.MORPH_CLOSE,np.ones((5,5),np.uint8)); s0=full*(sd<9.5).astype(np.uint8)   # кожа гладкая, аватарка пёстрая
    s0=cv2.copyMakeBorder(s0,0,0,60,0,cv2.BORDER_REPLICATE); s0=cv2.morphologyEx(s0,cv2.MORPH_OPEN,cv2.getStructuringElement(2,(29,29))); nn,ll,st,_=cv2.connectedComponentsWithStats(cv2.dilate(s0,np.ones((9,9),np.uint8))); kp=[j for j in range(1,nn) if st[j,0]<=62 and st[j,4]>2500]; s0=(np.isin(ll,kp)&(s0>0)).astype(np.uint8)[:,60:]
    s0=cv2.dilate(s0,cv2.getStructuringElement(2,(17,17)))*full
    # кончик пальца, смазанный движением: гладкое (значит, неразличимое) пятно кожи вплотную к руке — тоже рука
    lo=((G[...,2]-G[...,0]>15)&(G[...,2]-G[...,1]>4)&(G[...,2]-G[...,1]<82)&(G[...,2]>70)).astype(np.uint8)*(sd<10.5).astype(np.uint8); lo=cv2.morphologyEx(lo,cv2.MORPH_OPEN,cv2.getStructuringElement(2,(11,11)))
    for _ in range(4): s0=np.maximum(s0,lo*cv2.dilate(s0,cv2.getStructuringElement(2,(23,23))))
    s0=cv2.morphologyEx(s0,cv2.MORPH_CLOSE,cv2.getStructuringElement(2,(13,13))); s0=(cv2.GaussianBlur(s0.astype(np.float32),(0,0),3.2)>.5).astype(np.uint8)
    sk=s0[y0-max(0,y0-60):,x0:x1]; sk=cv2.erode(sk,np.ones((3,3),np.uint8))
    m*=1-np.maximum(bl,sk); m=cv2.GaussianBlur(m,(0,0),3.0)[...,None]
    w=np.zeros(r.shape[:2],np.uint8)[...,None].astype(np.float32); bz=np.zeros(r.shape[:2],np.uint8); cv2.fillPoly(bz,[np.int32(BEZ@A[:,:2].T+A[:,2]-[x0,y0])],1); w=np.maximum(w,bz[...,None]); m=m*(1-cv2.erode(bz,np.ones((3,3),np.uint8)))[...,None]; g=r*(1-w)+np.float32((236,233,238))*w; b=cv2.GaussianBlur(g,(0,0),6.5); r[:]=(r*(1-m)+b*m).astype(np.uint8); return f
def head(n):
    f=rd(SRC[n]); 
    if n<HK: f=hide(f,SRC[n])
    z=Z[n]; cy=CY[n]; R0=42 if n<HK else 118; C=cy+R0*z; u=np.arange(H,dtype=np.float32)/S
    my=np.where(u<C,u*R0/C,(u-cy)/z).astype(np.float32); mx=((np.arange(W,dtype=np.float32)/S-CX[n])/z).astype(np.float32)
    f=cv2.remap(f,np.repeat(mx[None],H,0),np.repeat(my[:,None],W,1),cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
    f=cv2.addWeighted(f,1.35,cv2.GaussianBlur(f,(0,0),1.9),-.35,0); f=cv2.LUT(f,LT[0 if n<HK else 1]); return cv2.multiply(f,VG3,dtype=cv2.CV_8U)
def grain(im,n): o=(n*37)%64; q=(n*23)%64; return cv2.add(im,NZ[o:o+H,q:q+W],dtype=cv2.CV_8U)
@lru_cache(None)
def txt(t,fn,sz,cx,cy,col,sh):
    tr=-.005; w=hbr.layout(fn,t,sz*S,tr*sz*S)[1]/S
    if w>562: sz=sz*562/w; w=562
    b=(cy+sz*.265)*S; y0=max(0,int(b-sz*S*1.3)); h=int(sz*S*2); f,o,_=hbr.masks(fn,t,sz*S,(cx-w/2)*S,b,W,h,track=tr*sz*S,stroke=sz*S*.006,y0=y0); o=np.maximum(f,o)
    s=np.maximum(np.clip(cv2.GaussianBlur(o,(0,0),sz*S*.045)*1.7,0,1)*sh,np.clip(cv2.GaussianBlur(o,(0,0),sz*S*.16)*1.5,0,1)*sh*.8); xs=np.where(o.max(0)>.3)[0]; ys=np.where(o.max(1)>.3)[0]
    return y0,o[...,None],s[...,None],np.float32(col),(xs[0]/S,xs[-1]/S,(y0+ys[0])/S,(y0+ys[-1])/S)
def put(im,b,a=1.): y,o,s,c,_=b; r=im[y:y+o.shape[0]]; o=o[:len(r)]*a; s=s[:len(r)]*a; q=r*(1-s); r[:]=(q*(1-o)+c*o+.5).clip(0,255).astype(np.uint8)
@lru_cache(None)
def rr(w,h,r):
    q=4; m=np.zeros((h*q,w*q),np.uint8); r*=q; cv2.rectangle(m,(r,0),(w*q-r,h*q),255,-1); cv2.rectangle(m,(0,r),(w*q,h*q-r),255,-1)
    for x,y in ((r,r),(w*q-r-1,r),(r,h*q-r-1),(w*q-r-1,h*q-r-1)): cv2.circle(m,(x,y),r,255,-1)
    return cv2.resize(m,(w,h),interpolation=cv2.INTER_AREA).astype(np.float32)[...,None]/255
def box(im,x,y,w,h,r,col):
    x,y,w,h,r=[int(round(v*S)) for v in (x,y,w,h,r)]; m=rr(w,h,r); q=im[y:y+h,x:x+w]; q[:]=(q*(1-m)+np.float32(col)*m+.5).astype(np.uint8)
def shadow(im,x,y,w,h):
    X,Y,w,h=[int(round(v*S)) for v in (x,y,w,h)]; p=30; m=np.zeros((h+2*p,w+2*p),np.float32); m[p+4:p+h+4,p:p+w]=.34; m=cv2.GaussianBlur(m,(0,0),10)
    y0,x0=max(0,Y-p),max(0,X-p); y1,x1=min(H,Y+h+p),min(W,X+w+p); m=m[y0-Y+p:y1-Y+p,x0-X+p:x1-X+p,None]; r=im[y0:y1,x0:x1]; r[:]=(r*(1-m)).astype(np.uint8)
@lru_cache(None)
def _star(r):
    q=6; n=int(r*2.6*S*q); m=np.zeros((n,n),np.uint8)
    for cx,cy,R in ((.44,.56,r),(.80,.22,r*.42),(.80,.80,r*.30)):
        P=[]; 
        for k in range(160): a=2*np.pi*k/160; c,s=np.cos(a),np.sin(a); P.append((cx*n+np.sign(c)*abs(c)**3*R*S*q,cy*n+np.sign(s)*abs(s)**3*R*S*q))
        cv2.fillPoly(m,[np.int32(P)],255,cv2.LINE_AA)
    k=n//q; return cv2.resize(m,(k,k),interpolation=cv2.INTER_AREA).astype(np.float32)[...,None]/255
def star(im,x,y,r):   # ✨ как в референсе
    m=_star(r); k=m.shape[0]; X,Y=int(x*S-k/2),int(y*S-k/2); q=im[Y:Y+k,X:X+k]; sh=cv2.GaussianBlur(m[...,0],(0,0),3)[...,None]*.5; q[:]=((q*(1-sh))*(1-m)+np.float32((70,200,255))*m).astype(np.uint8)
@lru_cache(None)
def _lab(L,top):
    """белая плашка: две строки одного кегля слиты в одну фигуру, внутренние углы скруглены — как «comment STORYTELLER»"""
    q=2; B=[]; y=0
    for t,sz in L: w=hbr.layout(BD,t,sz*S,0)[1]/S+sz*.86; h=sz*1.34; B.append((t,sz,y,w,h)); y+=h-2
    HH,WW=int(y*S*q)+8,int(max(b[3] for b in B)*S*q)+8; m=np.zeros((HH,WW),np.uint8); cx=WW/2; rd_=int(10*S*q)
    for t,sz,yy,w,h in B:
        x0,x1,y0,y1=[int(v) for v in (cx-w*S*q/2,cx+w*S*q/2,yy*S*q+4,(yy+h)*S*q+4)]; cv2.rectangle(m,(x0+rd_,y0),(x1-rd_,y1),255,-1); cv2.rectangle(m,(x0,y0+rd_),(x1,y1-rd_),255,-1)
        for a,b in ((x0+rd_,y0+rd_),(x1-rd_,y0+rd_),(x0+rd_,y1-rd_),(x1-rd_,y1-rd_)): cv2.circle(m,(a,b),rd_,255,-1)
    p=40; m=cv2.copyMakeBorder(m,p,p,p,p,cv2.BORDER_CONSTANT); m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,cv2.getStructuringElement(2,(2*int(8*S*q)+1,)*2))[p:-p,p:-p]
    return cv2.resize(m,(WW//q,HH//q),interpolation=cv2.INTER_AREA).astype(np.float32)[...,None]/255,B
def label(im,L,top):
    m,B=_lab(tuple(L),top); h,w=m.shape[:2]; X,Y=round(360*S-w/2),round(top*S)-2; q=im[Y:Y+h,X:X+w]; q[:]=(q*(1-m)+255*m).astype(np.uint8)
    for t,sz,y,_,hh in B: put(im,txt(t,BD,sz,360,top+y+hh/2+(sz*.07 if t.isupper() else 0),(14,14,14),0))
CS=[ws(c[0]) for c in CAP]; TX=[c[2] if len(c)>2 else " ".join(FIX.get(WD[i]["w"],WD[i]["w"]) for i in range(c[0],c[1]+1)) for c in CAP]
WY=lambda n:850 if n<HK else 948 if any(a<=n<b for a,b,*_ in Cs) or any(a<=n<b for a,b,*_ in LAB) else 258
def frame(n):
    im=grain(head(n),n)
    for a,b,c,top in Cs:
        if a<=n<b: k=c.at(n); x=getattr(c,'cx',360)-c.w/2; shadow(im,x,top,c.w,c.h); X,Y=round(x*S),round(top*S); im[Y:Y+k.shape[0],X:X+k.shape[1]]=k
    for a,b,L,top in LAB:
        if a<=n<b: label(im,L,top)
    for a,b,t,sz,cy,st in HDR:
        if a<=n<b:
            q=txt(t,BD,sz,360,cy,(255,255,255),.95); put(im,q)
            if st:
                for x in (q[4][0]-26,q[4][1]+26): star(im,x,cy-2,15)
    i=[k for k,s in enumerate(CS) if s<=n][-1]; put(im,txt(TX[i],BD,58 if WY(n)>400 else 62,360,WY(n),(255,255,255),.8 if WY(n)>400 else 1.)); return im
if __name__=="__main__":
    if sys.argv[1]=="still":
        for t in sys.argv[2].split(","): cv2.imwrite(f"rf/st_{float(t):05.2f}.png",frame(int(round(float(t)*30))))
    else:
        a,b,out=int(sys.argv[2]),min(int(sys.argv[3]),NF),sys.argv[4]
        pr=subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","bgr24","-s",f"{W}x{H}","-r","30","-i","-","-vf","scale=out_color_matrix=bt709:out_range=tv","-c:v","libx264","-crf","19","-preset","fast","-threads","1","-pix_fmt","yuv420p","-colorspace","bt709","-color_primaries","bt709","-color_trc","bt709",out],stdin=subprocess.PIPE)
        for n in range(a,b): pr.stdin.write(frame(n).tobytes())
        pr.stdin.close(); pr.wait(); print("ok",out,b-a)
