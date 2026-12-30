# b6 «5 видео про контент»: сетка лиц → 5 размытых превью → карточки n/5 → слово; кадр плавно следует за головой, затемнение краёв как в референсе
import json,sys,subprocess,numpy as np,cv2
cv2.setNumThreads(1)
from functools import lru_cache
from scipy.ndimage import gaussian_filter1d,minimum_filter1d
sys.path.insert(0,"/home/claude/reels-temp/tools"); import hbr
W,H,S=1080,1920,1.5; K=json.load(open("cuts0.json"))["frames"]; KEEP=np.array(json.load(open("keep.json"))); SRC=[n for a,b in K for n in range(a,b)]; SRC=[SRC[i] for i in KEEP]; NF=len(SRC); G=lambda n:int(np.searchsorted(KEEP,n)); F=lambda t:int(round(t*30)); AB,BL="fnt/inter24-700.ttf","fnt/AriBlk.TTF"
exec(open("scene.py").read())
# ---- сдвиг кадра: волосы не выше HAIR (720), плавно внутри каждого куска
M=json.load(open("meas.json")); mk=np.array([r[0] for r in M]); mv=np.array([r[1] for r in M],float); TY=[]; WBv=[]
SEG=[]
for a,b in K:
    c=[a]+[x for x in (932,1371,1775,2122,2621) if a<x<b]+[b]; SEG+=list(zip(c[:-1],c[1:]))
for j,(a,b) in enumerate(SEG):
    n=np.arange(a,b); q=(mk>=a)&(mk<b); h=np.interp(n,mk[q],mv[q]); lo=minimum_filter1d(h,2*WN[j]+1,mode="nearest"); TY+=list(gaussian_filter1d(np.maximum(HAIR[j]-lo,0),SG[j],mode="nearest"))
    w=np.stack([np.interp(n,mk[q],[M[i][3][c] for i in np.where(q)[0]]) for c in range(3)],1); WBv+=list(gaussian_filter1d(w,8,axis=0,mode="nearest"))
TY=np.array(TY)[KEEP]; WBv=np.array(WBv)[KEEP]
# ---- лицо на стыке стоит на месте: сдвиг кадра до и после стыка, затухает за ~1 с (nose.json — прыжок носа по исходнику)
CX=np.zeros(NF); NJ=json.load(open("nose.json")); JJ=[q[0] for q in NJ]; EDG=[0]+JJ+[NF]
def ramp(j,side):
    k=EDG.index(j); L=min(36,(EDG[k+1]-j if side>0 else j-EDG[k-1])); w=.5+.5*np.cos(np.pi*np.arange(L)/L); return (np.arange(j,j+L),w) if side>0 else (np.arange(j-1,j-1-L,-1),w)
for q in NJ:
    j=q[0]; dx=(q[1]+q[3])/2; dy=(q[2]+q[4])/2+TY[j]-TY[j-1]
    if abs(dx)>4: e=dx-np.sign(dx)*2; i,w=ramp(j,-1); CX[i]+=e/2*w; i,w=ramp(j,1); CX[i]-=e/2*w
    if abs(dy)>4: e=min(abs(dy)-2,72); i,w=ramp(j,-1 if dy>0 else 1); TY[i]+=e*w
OUT=[(round(q[0]/30,2),round(((q[1]+q[3])/2+CX[q[0]]-CX[q[0]-1])*1.5),round(((q[2]+q[4])/2+TY[q[0]]-TY[q[0]-1])*1.5)) for q in NJ]
p=np.load("vig.npy"); y,x=np.mgrid[0:H,0:W].astype(np.float32); x/=S;y/=S; cx,cy,al,ar,at,ab,q,g=p[1:]
VIG=np.exp(-np.power(np.sqrt(np.where(x<cx,(cx-x)/al,(x-cx)/ar)**2+np.where(y<cy,(cy-y)/at,(y-cy)/ab)**2)+1e-6,q)).astype(np.float32)
VIG=np.maximum(VIG,.06)[...,None]
def grade(f,n):   # стена → цвет стены референса в центре, контраст чуть плотнее, затем виньетка
    f=f.astype(np.float32)*(np.float32(WALL)/WBv[n].astype(np.float32)); return f
@lru_cache(None)
def block(t,fn,size,cy,st,sh,tr=0):   # белая надпись: тонкая чёрная обводка + мягкая тень
    w=hbr.layout(fn,t,size*S,tr*S)[1]; b=(cy+size*.36)*S; y0=int(b-size*S*1.5); h=int(size*S*2.4)
    f,o,_=hbr.masks(fn,t,size*S,W/2-w/2,b,W,h,track=tr*S,stroke=size*S*st,y0=y0); s=np.clip(cv2.GaussianBlur(o,(0,0),sh*S)*1.15,0,1)*.62; o=np.maximum(o,s); xs=np.where(f.max(0)>.3)[0]
    return y0,o[...,None],f[...,None]*255,(xs[0]/S,xs[-1]/S)
def put(im,b): y,o,c,_=b; r=im[y:y+o.shape[0]]; r[:]=(r*(1-o)+c+.5).clip(0,255).astype(np.uint8)
@lru_cache(None)
def card(k,w,h): return cv2.resize(cv2.imread(f"card{k}.png"),(round(w*S),round(h*S)),interpolation=cv2.INTER_AREA)
@lru_cache(None)
def pix(k,w,h): i=card(k,w,h); s=cv2.resize(i,(16,12),interpolation=cv2.INTER_AREA); return cv2.resize(s,(i.shape[1],i.shape[0]),interpolation=cv2.INTER_NEAREST)
@lru_cache(None)
def face(nm,x,y,s,w):
    c=cv2.imread(f"pin/{nm}.png")[y:y+s,x:x+s]; q=round(w*S); return cv2.resize(c,(q,q),interpolation=cv2.INTER_AREA if s>q else cv2.INTER_LANCZOS4)
def paste(im,i,x,y): X,Y=round(x*S),round(y*S); im[Y:Y+i.shape[0],X:X+i.shape[1]]=i
cap=cv2.VideoCapture("src.mp4"); _p=[-9]
def head(n):
    s=SRC[n]
    if s!=_p[0]+1: cap.set(1,s)
    f=cap.read()[1]; _p[0]=s; return f
_u=np.arange(W,dtype=np.float32)/S; _s=np.clip(np.minimum(_u,720-_u)/150,0,1); SX=np.repeat((_s*_s*(3-2*_s))[None],H,0)   # края кадра остаются на месте, стена у краёв чуть тянется
MX=np.repeat((np.arange(W,dtype=np.float32)/S-.17)[None],H,0); VIG3=np.repeat(VIG,3,2); NZ=np.repeat(np.random.default_rng(1).normal(0,1.1,(H+64,W+64,1)).round().astype(np.int16),3,2)   # лёгкое зерно: без ступенек на градиенте
def frame(n):
    f=head(n); ty=float(TY[n]); u=np.arange(H,dtype=np.float32)/S; C=ty+190   # верхние 190+ty строк — чистая стена, тянем её
    m=np.where(u<C,u*190/C,u-ty).astype(np.float32)-.17; my=np.repeat(m[:,None],W,1)
    cx=float(CX[n]); mx=MX if abs(cx)<.05 else MX-cx*SX; im=cv2.remap(f,mx,my,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE); im=cv2.addWeighted(im,1.45,cv2.GaussianBlur(im,(0,0),1.6),-.45,0)
    g=(np.float32(WALL)/WBv[n].astype(np.float32)); im=cv2.multiply(im,VIG3*g,dtype=cv2.CV_16S); o=(n*37)%64; q=(n*23)%64; im=cv2.add(im,NZ[o:o+H,q:q+W],dtype=cv2.CV_8U)
    draw(im,n)
    c=[s for s in SUBS if F(s[0])<=n]; t=(c[-1] if c else SUBS[0])[1]
    if t: put(im,block(t,AB,SZ,SCY,.05,2.2,.5))
    return im
if __name__=="__main__":
    if sys.argv[1]=="still":
        for t in sys.argv[2].split(","): cv2.imwrite(f"rf/st_{t}.png",frame(F(float(t))))
    else:
        a,b,out=int(sys.argv[2]),int(sys.argv[3]),sys.argv[4]
        pr=subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","bgr24","-s",f"{W}x{H}","-r","30","-i","-","-vf","scale=out_color_matrix=bt709:out_range=tv","-c:v","libx264","-crf","18","-preset","veryfast","-threads","1","-pix_fmt","yuv420p","-colorspace","bt709","-color_primaries","bt709","-color_trc","bt709",out],stdin=subprocess.PIPE)
        for n in range(a,b): pr.stdin.write(frame(n).tobytes())
        pr.stdin.close(); pr.wait(); print("ok",out,b-a)
