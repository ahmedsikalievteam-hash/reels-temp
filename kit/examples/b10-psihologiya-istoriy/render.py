# b10 «Психология историй» (колесо историй, референс @jun_yuh). Координаты — масштаб 720, вывод 1080×1920, 30 к/с
import json,sys,subprocess,numpy as np,cv2
cv2.setNumThreads(1)
from functools import lru_cache
from scipy.ndimage import gaussian_filter1d
sys.path.insert(0,"/home/claude/reels-temp/tools"); import hbr
from cards import *
W,H=1080,1920; BD="/home/claude/fonts/Montserrat-500.ttf"; LB="/home/claude/fonts/Montserrat-700.ttf"
K=json.load(open("cuts.json"))["frames"]; SRC=[f for a,b in K for f in range(a,b)]; NF=len(SRC); J=[0]+[int(x) for x in np.cumsum([b-a for a,b in K])]
WD=json.load(open("fw.json"))
def ws(i):
    f=int(round((WD[i]["s"]-.03)*30)) if i else 0; q=[j for j in J if 0<abs(f-j)<=4]; return q[0] if q else f
exec(open("scene.py").read())
# ---- камера: человек целиком, кадр опущен под карточки; на стыках нос стоит на месте
from scipy.ndimage import maximum_filter1d
T=np.load("trk.npy"); _t={int(x[0]):x for x in T}; NX=np.array([720-_t[f][1] for f in SRC]); NY=np.array([_t[f][2] for f in SRC]); CAPT=np.array([_t[f][5] for f in SRC]); LIP=np.array([_t[f][3] for f in SRC])
# крупность меняется на стыках, как у автора: 1,0 / 1,10 / 1,15 / 1,20 от общей
ZK=np.ones(NF)
for a,b,k in ((0,ws(16),1.14),(ws(40),ws(57),1.15),(ws(107),ws(133),1.2),(ws(153),ws(164),1.1),(ws(217),ws(229),1.2),(ws(275),ws(298),1.1)): ZK[a:b]=k
ZK[:ws(16)]*=np.linspace(.995,1,ws(16)); Z=1.08*ZK; X0,Y0,C0=np.median(NX),np.median(NY),np.median(CAPT[CAPT>30])
# лицо на стыке не прыгает: поправка растянута на весь кусок и не быстрее 0,6 px за кадр (глазом камера стоит)
SEG=list(zip(J[:-1],J[1:])); nS=len(SEG)
def steady(A,a0,l0,l1,lim,vmax):
    v=(A-a0)*Z; I=np.eye(2*nS); M=[]; y=[]
    for k,(a,b) in enumerate(SEG):
        for q,t in ((2*k,np.median(v[a:a+max(4,(b-a)//3)])),(2*k+1,np.median(v[b-max(4,(b-a)//3):b]))): M.append(I[q]*l0); y.append(-l0*t)
        M.append((I[2*k+1]-I[2*k])*l1*60/(b-a)); y.append(0)
        if k: M.append(I[2*k]-I[2*k-1]); y.append(-(v[a:a+3].mean()-v[a-3:a].mean()))
    o=np.linalg.lstsq(np.array(M,float),np.array(y,float),rcond=None)[0]; R_=np.zeros(NF)
    for k,(a,b) in enumerate(SEG):
        s_,e_=np.clip(o[2*k:2*k+2],-lim,lim); m_=(s_+e_)/2; h_=np.clip((e_-s_)/2,-vmax*(b-a)/2,vmax*(b-a)/2); t=np.linspace(-1,1,b-a); R_[a:b]=m_+h_*(1.5*t-.5*t**3 if b-a>40 else t)
    return R_
CX=np.clip(steady(NX,X0,.22,.35,40,.6)+360-X0*Z,720*(1-Z),0); CY=steady(NY,Y0,.3,.5,60,.4)+C0*(1-Z)+146.
NEED=np.full(NF,428.); NEED[:ws(7)]=416.
for a,b,c,top in Cs:   # верх кепки не выше низа карточки
    if abs(getattr(c,'cx',360)-360)<60 and top+c.h<460: NEED[a:b]=np.maximum(NEED[a:b],top+c.h+28)
_d=np.maximum(0,NEED-(CAPT*Z+CY)); _d[CAPT<30]=0
for a,b in SEG: CY[a:b]+=np.percentile(_d[a:b],99)
for _ in range(12):   # без смены крупности лицо на стыке по высоте почти не прыгает: опускаем того, кто выше
    for k in range(1,nS):
        (a0,e),(e,b1)=SEG[k-1],SEG[k]
        if abs(Z[e]-Z[e-1])>.01: continue
        j_=(NY[e:e+3]*Z[e:e+3]+CY[e:e+3]).mean()-(NY[e-3:e]*Z[e-3:e]+CY[e-3:e]).mean()
        if j_<-9: CY[e:b1]+=-j_-9
        elif j_>9: CY[a0:e]+=j_-9
# баланс белого камеры плавал — ровняем по стене (только цвет)
WB=np.load("wb.npy")
# свет не рисуем: ни виньетки, ни затемнения стены (фундамент, правило 1)
NZ=np.repeat(np.random.default_rng(1).normal(0,1.2,(H+64,W+64,1)).round().astype(np.int16),3,2)
def crv(p):
    from scipy.interpolate import PchipInterpolator
    a=np.array(p); return np.clip(PchipInterpolator(a[:,0],a[:,1])(np.arange(256)/255)*255,0,255)
LT=np.stack([crv(c) for c in (((0,.02),(.12,.085),(.35,.30),(.6,.575),(.85,.81),(1,.955)),((0,.015),(.12,.08),(.35,.31),(.6,.595),(.85,.83),(1,.97)),((0,.01),(.12,.073),(.35,.32),(.6,.615),(.85,.845),(1,.978)))],1)
def lut(n): return np.stack([np.interp(np.clip(np.arange(256)*WB[n,c],0,255),np.arange(256),LT[:,c]) for c in range(3)],1).round().astype(np.uint8)[None]
import os
SF="orig.mp4" if os.path.exists("orig.mp4") else "B.mp4"   # оригинал из iCloud, если уже скачан
cap=cv2.VideoCapture(SF); SW=cap.get(3)/720; BIG=SW>=1.4; _p=[-9]
def rd(s):
    if s!=_p[0]+1: cap.set(1,s)
    f=cap.read()[1]; _p[0]=s; return cv2.flip(f,1)
def head(n):
    f=rd(SRC[n]); z=Z[n]*4/3; f=f if BIG else cv2.bilateralFilter(f,7,11,3)
    z=Z[n]; cy=CY[n]; R0=118; C=cy+R0*z; u=np.arange(H,dtype=np.float32)/S
    my=(np.where(u<C,u*R0/C,(u-cy)/z)*SW).astype(np.float32); mx=((np.arange(W,dtype=np.float32)/S-CX[n])/z*SW).astype(np.float32)   # исходник 540×960
    f=cv2.remap(f,np.repeat(mx[None],H,0),np.repeat(my[:,None],W,1),cv2.INTER_AREA if 0 else cv2.INTER_CUBIC if BIG else cv2.INTER_LANCZOS4,borderMode=cv2.BORDER_REPLICATE)
    f=cv2.addWeighted(f,1.15,cv2.GaussianBlur(f,(0,0),1.2),-.15,0) if BIG else cv2.addWeighted(f,1.5,cv2.GaussianBlur(f,(0,0),2.6),-.5,0); return cv2.LUT(f,lut(n))
def grain(im,n):
    if BIG: return im   # у оригинала своё зерно
    o=(n*37)%64; q=(n*23)%64; return cv2.add(im,NZ[o:o+H,q:q+W],dtype=cv2.CV_8U)
@lru_cache(None)
def txt(t,fn,sz,cx,cy,col,sh):
    tr=.013; w=hbr.layout(fn,t,sz*S,tr*sz*S)[1]/S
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
def _em(name,k):
    i=cv2.imread("emoji/"+name,-1).astype(np.float32); a=i[...,3:]/255; n=round(k*S); q=cv2.resize(np.concatenate([i[...,:3]*a,a],2),(n,n),interpolation=cv2.INTER_AREA); return q[...,:3],q[...,3:]
def emoji(im,name,k,cx,cy):   # настоящий эппловский смайлик, как у автора; своих не рисуем
    c,a=_em(name,k); n=c.shape[0]; X,Y=round(cx*S-n/2),round(cy*S-n/2); q=im[Y:Y+n,X:X+n]; q[:]=(q*(1-a)+c+.5).clip(0,255).astype(np.uint8)
@lru_cache(None)
def _lab(L,top):
    """белая плашка: две строки одного кегля слиты в одну фигуру, внутренние углы скруглены — как «comment STORYTELLER»"""
    q=2; B=[]; y=0
    for t,sz in L: w=hbr.layout(BD,t,sz*S,.013*sz*S)[1]/S+sz*.66; h=sz*1.36+(.12*sz)*((t==L[0][0])+(t==L[-1][0])); B.append((t,sz,y,w,h)); y+=h-2
    HH,WW=int(y*S*q)+8,int(max(b[3] for b in B)*S*q)+8; m=np.zeros((HH,WW),np.uint8); cx=WW/2; rd_=int(10*S*q)
    for t,sz,yy,w,h in B:
        x0,x1,y0,y1=[int(v) for v in (cx-w*S*q/2,cx+w*S*q/2,yy*S*q+4,(yy+h)*S*q+4)]; cv2.rectangle(m,(x0+rd_,y0),(x1-rd_,y1),255,-1); cv2.rectangle(m,(x0,y0+rd_),(x1,y1-rd_),255,-1)
        for a,b in ((x0+rd_,y0+rd_),(x1-rd_,y0+rd_),(x0+rd_,y1-rd_),(x1-rd_,y1-rd_)): cv2.circle(m,(a,b),rd_,255,-1)
    p=40; m=cv2.copyMakeBorder(m,p,p,p,p,cv2.BORDER_CONSTANT); m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,cv2.getStructuringElement(2,(2*int(8*S*q)+1,)*2))[p:-p,p:-p]
    return cv2.resize(m,(WW//q,HH//q),interpolation=cv2.INTER_AREA).astype(np.float32)[...,None]/255,B
def label(im,L,top):
    m,B=_lab(tuple(L),top); h,w=m.shape[:2]; X,Y=round(360*S-w/2),round(top*S)-2; q=im[Y:Y+h,X:X+w]; q[:]=(q*(1-m)+255*m).astype(np.uint8)
    for t,sz,y,_,hh in B: put(im,txt(t,BD,sz,360,top+y+hh/2+(sz*.07 if t.isupper() else 0)+(.06*sz*((t==L[0][0])-(t==L[-1][0]))),(14,14,14),0))
CS=[ws(c[0]) for c in CAP]; TX=[c[2] if len(c)>2 else " ".join(FIX.get(WD[i]["w"],WD[i]["w"]) for i in range(c[0],c[1]+1)) for c in CAP]
_lp=LIP*Z+CY; LOW=[(a,b,max(985,round(float(_lp[a:b].max())+52))) for a,b in LOWW]   # слово под губой, не на ней; высота одна на всю сцену
WY=lambda n:next((y for a,b,y in LOW if a<=n<b),334)
def frame(n):
    im=grain(head(n),n)
    for a,b,c,top in Cs:
        if a<=n<b: k=c.at(n); x=getattr(c,'cx',360)-c.w/2; shadow(im,x,top,c.w,c.h); X,Y=round(x*S),round(top*S); im[Y:Y+k.shape[0],X:X+k.shape[1]]=k
    for a,b,L,top in LAB:
        if a<=n<b: label(im,L,top)
    for a,b,t,sz,cy,st in HDR:
        if a<=n<b:
            q=txt(t,BD,sz,360+(24 if st==2 else 0),cy,(255,255,255),.95); put(im,q)
            if st==1:
                for x in (q[4][0]-26,q[4][1]+26): emoji(im,"sparkles_2728.png",44,x,cy-2)
            if st==2: emoji(im,"cross-mark_274c.png",32,q[4][0]-25,cy)
    i=[k for k,s in enumerate(CS) if s<=n]; lo=WY(n)>400
    if i: put(im,txt(TX[i[-1]],BD,61.5,360,WY(n),(255,255,255),.85 if lo else 1.))
    return im
if __name__=="__main__":
    if sys.argv[1]=="still":
        for t in sys.argv[2].split(","): cv2.imwrite(f"rf/st_{float(t):05.2f}.png",frame(int(round(float(t)*30))))
    else:
        a,b,out=int(sys.argv[2]),min(int(sys.argv[3]),NF),sys.argv[4]
        pr=subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","bgr24","-s",f"{W}x{H}","-r","30","-i","-","-vf","scale=out_color_matrix=bt709:out_range=tv","-c:v","libx264","-crf","16","-preset","medium","-threads","1","-pix_fmt","yuv420p","-colorspace","bt709","-color_primaries","bt709","-color_trc","bt709",out],stdin=subprocess.PIPE)
        for n in range(a,b): pr.stdin.write(frame(n).tobytes())
        pr.stdin.close(); pr.wait(); print("ok",out,b-a)
