# b5 «Почему время летит»: коллаж над головой с волновым въездом (реф.: сжатие времени), заголовок и титры TikTok Sans
import json,sys,subprocess,numpy as np,cv2
sys.path.insert(0,"/home/claude/reels-temp/tools"); import hbr
from functools import lru_cache
W,H,S=1080,1920,1.5; TY=70; K=json.load(open("cuts.json"))["frames"]; SRC=[n for a,b in K for n in range(a,b)]; NF=len(SRC); F=lambda t:int(round(t*30))
FT="/home/claude/fonts/tiktok-o16-w600.ttf"
@lru_cache(None)
def block(lines,size,cy,step):   # надпись: белый TikTok Sans 600, круглая чёрная обводка 0,057 кегля
    A=np.zeros((H,W),np.float32);O=A.copy(); n=len(lines); b0=cy-(n-1)*step/2+size*.36
    for i,t in enumerate(lines):
        w=hbr.layout(FT,t,size*S)[1]; b=(b0+i*step)*S; y0=int(b-size*S*1.3); h=int(size*S*1.9)
        f,o,_=hbr.masks(FT,t,size*S,W/2-w/2,b,W,h,stroke=size*S*.057,y0=y0); A[y0:y0+h]=np.maximum(A[y0:y0+h],f); O[y0:y0+h]=np.maximum(O[y0:y0+h],o)
    ys=np.where(O.max(1)>0)[0]; y0,y1=ys[0],ys[-1]+1; xs=np.where(O.max(0)>0)[0]; return y0,O[y0:y1,:,None],A[y0:y1,:,None]*255,(xs[0]/S,xs[-1]/S)
def put(im,b): y,o,c,_=b; r=im[y:y+o.shape[0]]; r[:]=(r*(1-o)+c+.5).clip(0,255).astype(np.uint8)
# ---- картинки
def ref_frames(a,b,box):
    c=cv2.VideoCapture("ref.mp4"); c.set(1,a); R=[]
    for _ in range(a,b): f=c.read()[1]; R.append(f[box[1]:box[3],box[0]:box[2]])
    return R
def fit(i,w,h,cx=.5,cy=.5,z=1.0):   # заполнить w×h (в 720) вокруг точки
    w,h=int(round(w*S)),int(round(h*S)); H0,W0=i.shape[:2]; k=max(w/W0,h/H0)*z; cw,ch=w/k,h/k; x=min(max(cx*W0-cw/2,0),W0-cw); y=min(max(cy*H0-ch/2,0),H0-ch)
    c=i[int(round(y)):int(round(y+ch)),int(round(x)):int(round(x+cw))]; return cv2.resize(c,(w,h),interpolation=cv2.INTER_AREA if k<1 else cv2.INTER_LANCZOS4)
P=lambda n:cv2.imread(f"pin/{n}.png")
RING=ref_frames(8,122,(381,137,647,489)); HEAD=ref_frames(317,393,(368,177,662,466)); GL=ref_frames(260,261,(60,180,348,466))[0]; PAPER=cv2.imread("paper_ru.png"); TREE=ref_frames(1100,1101,(438,154,632,348))[0]
def loop(R,n,w,h): L=len(R); k=n%(2*L-2); k=k if k<L else 2*L-2-k; return fit(R[k],w,h)
@lru_cache(None)
def st(n,w,h,cx,cy,z): return fit(P(n) if isinstance(n,str) else {1:GL,2:PAPER,3:TREE}[n],w,h,cx,cy,z)
T0=json.load(open("times.json"))
exec(open("scene.py").read())
def wave(i,n,vert=False,N=6,bl=.42,zub=True):   # въезд: содержимое сдвинуто и смазано по волне, 9 кадров, затухает
    if n>=N: return i,None
    if vert: a,m=wave(np.rot90(i).copy(),n,False,N,bl,zub); return np.rot90(a,-1).copy(),(None if m is None else np.rot90(m,-1).copy())
    h,w=i.shape[:2]; d=(1-n/N)**3; y=np.arange(h,dtype=np.float32); tri=2*abs((y/(h/8.5))%1-.5)-.5; tri2=np.sin(y/h*2*np.pi*13+n)*.25
    sh=(w*.62*d+w*.34*d*(tri+tri2))
    X=np.arange(w,dtype=np.float32)[None]-sh[:,None]; a=cv2.remap(i,X.astype(np.float32),np.repeat(y[:,None],w,1),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    b=int(w*bl*d)|1
    if b>2: a=cv2.blur(a,(b,1),borderType=cv2.BORDER_REPLICATE)
    m=None
    if n==0 and zub: e=np.clip((np.arange(w,dtype=np.float32)[None]-w*(.12+.5*(tri+.5))[:,None])/(w*.16),0,1); m=e[...,None]
    return a,m
def paste(im,i,x,y,m=None):
    h,w=i.shape[:2]; r=im[y:y+h,x:x+w]; i=i[:r.shape[0],:r.shape[1]]
    r[:]=i if m is None else (r*(1-m[:r.shape[0],:r.shape[1]])+i*m[:r.shape[0],:r.shape[1]]).astype(np.uint8)
cap=cv2.VideoCapture("src_a.mov"); _p=[-9]
def head(n):
    s=SRC[n]
    if s!=_p[0]+1: cap.set(1,s)
    f=cap.read()[1]; _p[0]=s; return f
WB=np.float32((135,165,192))
def frame(n):
    f=head(n); g=WB/f[20:100,300:700].reshape(-1,3).mean(0)   # ровный баланс белого: стена всегда одного цвета
    f=(f.astype(np.float32)*g).clip(0,255).astype(np.uint8)
    im=np.empty((H,W,3),np.uint8); im[190:]=f[120:120+H-190]; im[:190]=cv2.resize(f[:121],(W,191),interpolation=cv2.INTER_CUBIC)[:190]
    for a,b,kind,arg,x,y,w,h,an in PICS:
        if not F(a)<=n<F(b): continue
        d=n-F(a); i=st(kind,w,h,*arg) if kind not in("ring","head") else loop(RING if kind=="ring" else HEAD,d,w,h); m=None
        if an: i,m=wave(i,d,an[0]=="v",bl=.15 if kind==2 else .42,zub="-" not in an)
        paste(im,i,int(round(x*S)),int(round(y*S)),m)
    for a,b in TITLE_T:
        if F(a)<=n<F(b): put(im,block(TITLE,34,TCY,37))
    c=[s for s in SUBS if F(s[0])<=n]
    if c: put(im,block(tuple(c[-1][1].split("|")),SZ,SCY,SZ*1.02))
    return im
if __name__=="__main__":
    if sys.argv[1]=="still":
        for t in sys.argv[2].split(","): cv2.imwrite(f"rf/st_{t}.png",frame(F(float(t))))
    else:
        a,b,out=int(sys.argv[2]),int(sys.argv[3]),sys.argv[4]
        p=subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","bgr24","-s",f"{W}x{H}","-r","30","-i","-","-vf","scale=out_color_matrix=bt709:out_range=tv","-c:v","libx264","-crf","17","-preset","veryfast","-threads","2","-pix_fmt","yuv420p","-colorspace","bt709","-color_primaries","bt709","-color_trc","bt709",out],stdin=subprocess.PIPE)
        for n in range(a,b): p.stdin.write(frame(n).tobytes())
        p.stdin.close(); p.wait(); print("ok",out,b-a)
