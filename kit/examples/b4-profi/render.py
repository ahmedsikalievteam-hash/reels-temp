# b4 «Бросай больше»: чёрный кадр, окно 980×980, врезки, живая типографика (реф. @austingeorgas)
import json,sys,subprocess,numpy as np,cv2
sys.path.insert(0,"/home/claude/reels-temp/tools"); import hbr
from functools import lru_cache
W,H,S=1080,1920,1.5; WX,WY,WS,WR=50,470,980,50
K=json.load(open("cuts.json"))["frames"]; NF=sum(b-a for a,b in K); F=lambda t:int(round(t*30))
SANS="fonts_try/NimbusSans-Bold.ttf"; SCR="fonts_try/GreatVibes-Regular.ttf"
# ---------- окно
_m=np.zeros((WS*4,WS*4),np.uint8); r=WR*4
cv2.rectangle(_m,(r,0),(WS*4-r-1,WS*4-1),255,-1); cv2.rectangle(_m,(0,r),(WS*4-1,WS*4-r-1),255,-1)
for p in ((r,r),(WS*4-r-1,r),(r,WS*4-r-1),(WS*4-r-1,WS*4-r-1)): cv2.circle(_m,p,r,255,-1)
WM=(cv2.resize(_m,(WS,WS),interpolation=cv2.INTER_AREA)/255.).astype(np.float32)[...,None]
# ---------- текст
@lru_cache(None)
def glyphs(t,size,scr=False):
    """маска (по чернилам) и сдвиги: ox — от точки начала строки до левого края, oy — от базы до верха; 1080"""
    p=SCR if scr else SANS; s=size*S; sx=1.0 if scr else 1.12; tr=0 if scr else -.04*s
    w=hbr.layout(p,t,s,tr)[1]; w0,h0=int(w+s*2.2),int(s*2.6); b=s*1.6
    f,_,_=hbr.masks(p,t,s,s,b,w0,h0,track=tr); 
    if sx!=1: f=cv2.resize(f,(int(round(w0*sx)),h0),interpolation=cv2.INTER_CUBIC).clip(0,1)
    ys,xs=np.where(f>.02); y0,y1,x0,x1=ys[0],ys[-1]+1,xs.min(),xs.max()+1
    return f[y0:y1,x0:x1].astype(np.float32),x0-s*sx,y0-b,w*sx
IT=[]   # элементы: t0,t1,маска,x,y,режим,вход,выход(кадры),за человеком,сдвиг(ось,D,T)
def add(t,a,b,size=41,base=None,cx=360,mode="N",inn="cut",out=0,scr=False,behind=False,slide=None,left=None,yc=636):
    m,ox,oy,w=glyphs(t,size,scr)
    if base is None: base=yc+size*.36
    x=left*S if left is not None else cx*S-m.shape[1]/2
    IT.append(dict(t0=F(a),t1=F(b),m=m,x=int(round(x)),y=int(round(base*S+oy)),mode=mode,inn=inn,out=out,behind=behind,slide=slide,txt=t))
def row(words,times,end,size=41,cx=360,yc=636,**k):
    full=" ".join(words); fm,fox,_,_=glyphs(full,size); X0=cx*S-fm.shape[1]/2-fox
    for i,(w,t) in enumerate(zip(words,times)):
        pre=" ".join(words[:i])+(" " if i else ""); s=size*S
        adv=(hbr.layout(SANS,pre+"н",s,-.04*s)[1]-hbr.layout(SANS,"н",s,-.04*s)[1])*1.12 if i else 0
        add(w,t,end,size,left=(X0+adv+glyphs(w,size)[1])/S,yc=yc,**k)
T=836; SL=("x",33,26)    # T — высота текста на Ахмеде: по бороде, не на лице
exec(open("titles.py").read())
# ---------- врезки
@lru_cache(None)
def still(n):
    i=cv2.imread(f"pin/{n}.png"); m=cv2.imread(f"pin/{n}_m.png",0); return i,(m if m is not None else None)
def crop(i,cx,cy,w,m=None):   # квадрат: центр и ширина в долях ширины картинки
    h,W_=i.shape[:2]; k=WS/(w*W_); M=np.float32([[k,0,WS/2-cx*W_*k],[0,k,WS/2-cy*h*k]])
    if k<.6: 
        q=.75/ (k/.75) if False else 1
    fl=cv2.INTER_AREA if k<1 else cv2.INTER_CUBIC
    if k<.7:   # большое уменьшение: сначала ужать
        q=k/.95; i=pre(id(i),q,i); M[:, :2]/=q
        if m is not None: m=pre(id(m),q,m)
    return cv2.warpAffine(i,M,(WS,WS),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT_101),(cv2.warpAffine(m,M,(WS,WS)).astype(np.float32)/255 if m is not None else None)
_P={}
def pre(k,q,i):
    key=(k,round(q,1))
    if key not in _P: _P[key]=(cv2.resize(i,None,fx=q,fy=q,interpolation=cv2.INTER_AREA),q)
    a,q0=_P[key]
    return a if abs(q0-q)<1e-9 else cv2.resize(i,None,fx=q,fy=q,interpolation=cv2.INTER_AREA)
KC=cv2.VideoCapture("br/MVMTuU2orss.mp4"); KFPS=30000/1001; _kp=[-9]
def kobe(ts):
    n=int(round(ts*KFPS))
    if n!=_kp[0]+1:
        KC.set(cv2.CAP_PROP_POS_FRAMES,n)
    if n==_kp[0]: return _kp[1]
    ok,f=KC.read(); _kp[:]=[n,f]; return f
def grade_k(f):      # тёмный киношный матч: чёрное вниз, контраст, чуть теплее, виньетка
    x=f.astype(np.float32)/255; g=x.mean(2,keepdims=True); x=g+(x-g)*.86; x=np.clip((x-.05)*1.12,0,1)**1.28; return (x*VG*255).clip(0,255).astype(np.uint8)
_y,_x=np.mgrid[0:WS,0:WS].astype(np.float32)/WS-.5; VG=(1-.62*np.clip((_x**2+_y**2)*1.7,0,1))[...,None]
def grade_h(f):      # Ахмед: контраст чуть выше, фон холоднее — без пересвета
    x=f.astype(np.float32)/255; s=x*x*(3-2*x); x=x*.62+s*.38; return (x*np.float32((1.035,1.0,.975))*255).clip(0,255).astype(np.uint8)
def grade_s(f): return (f.astype(np.float32)*(.35+.65*VG)).astype(np.uint8)
TILES=cv2.imread("tiles.png") if __import__("os").path.exists("tiles.png") else None
def grid(t,n):
    im=np.zeros((WS,WS,3),np.float32); gx,gy=5,4; g=14; tw=(WS-g*(gx+1))/gx; th=(WS-g*(gy+1))/gy; t0,tl=GRID["t0"],GRID["lit"]
    for k in range(20):
        ap=np.clip((n-F(t0)-ORD[k]*1.0)/4,0,1)
        if ap<=0: continue
        c,r_=k%gx,k//gx; x,y=int(g+c*(tw+g)),int(g+r_*(th+g)); w_,h_=int(tw),int(th)
        a=TILES[r_*300:(r_+1)*300,c*240:(c+1)*240]; a=cv2.resize(a,(w_,h_),interpolation=cv2.INTER_AREA).astype(np.float32)
        lit=GRID["f"](t,n)
        b=(.78 if t<41.73 else .40) if lit is None else (1.12 if k==lit else .16)
        im[y:y+h_,x:x+w_]=(a*b*ap).clip(0,255)*TM(w_,h_)
        if lit==k: 
            e=ring(w_,h_); im[y:y+h_,x:x+w_]=im[y:y+h_,x:x+w_]*(1-e)+255*e
    return im.astype(np.uint8)
@lru_cache(None)
def TM(w,h,R=16):
    m=np.zeros((h*4,w*4),np.uint8); r=R*4; cv2.rectangle(m,(r,0),(w*4-r-1,h*4-1),255,-1); cv2.rectangle(m,(0,r),(w*4-1,h*4-r-1),255,-1)
    for p in ((r,r),(w*4-r-1,r),(r,h*4-r-1),(w*4-r-1,h*4-r-1)): cv2.circle(m,p,r,255,-1)
    return (cv2.resize(m,(w,h),interpolation=cv2.INTER_AREA)/255.).astype(np.float32)[...,None]
@lru_cache(None)
def ring(w,h): 
    o=TM(w,h)[...,0]; i=np.zeros_like(o); q=TM(w-8,h-8,13)[...,0]; i[4:h-4,4:w-4]=q; return np.clip(o-i,0,1)[...,None]
rng=np.random.default_rng(4); ORD=rng.permutation(20)*.7
base=cv2.VideoCapture("base.mp4"); _bp=[-9]
def head(n):
    if n!=_bp[0]+1: base.set(cv2.CAP_PROP_POS_FRAMES,n)
    ok,f=base.read(); _bp[0]=n; return f
DIM={'mb_8':.65,'wa_21':.75}
def shot(n):
    s=[x for x in SHOTS if x[0]<=n][-1]; e=[x[0] for x in SHOTS if x[0]>n]; return s,(e[0] if e else NF)
LIPS=json.load(open("lips.json"))
def scene(n,ref=None):
    s,e=shot(n if ref is None else ref); u=np.clip((n-s[0])/max(e-s[0],1),0,1); k=s[1]; a=s[2:]
    if k=="head":   # нижняя губа всегда на одной высоте окна, титр — под ней
        f=head(min(n,NF-1)); z=a[0]; lp=LIPS[str(s[0])]; cy=(lp[0]+(.5-a[1])*720/z)/1280; cx=float(np.clip(lp[2]/720,.5/z,1-.5/z)); c,_=crop(f,cx,cy,1/z); return grade_h(c),None
    if k=="still": c,m=crop(*[still(a[0])[0],a[1]+(a[5]-a[1])*u,a[2]+(a[6]-a[2])*u,a[3]*(a[4]**u)],still(a[0])[1]); return (grade_s(c)*DIM.get(a[0],1.)).astype(np.uint8),m
    if k=="kobe": f=kobe(a[0]+(n-s[0])/30*a[1]); h,w=f.shape[:2]; c,_=crop(f,a[2],a[3],a[4]*(a[5]**u)*h/w); return grade_k(c),None
    if k=="grid": return grid(n/30,n),None
    return np.zeros((WS,WS,3),np.uint8),None
def win(n):
    for c,kind in FX:
        d=n-c
        if kind=="flash" and -2<=d<=2:
            if d==0: return np.full((WS,WS,3),250,np.uint8),None
            g={-2:2.6,-1:7,1:5.5,2:2.2}[d]; f,m=scene(n); return np.clip(f.astype(np.float32)*g+(12 if abs(d)==1 else 0),0,255).astype(np.uint8),m
        if kind=="pop" and d==0: f,m=scene(n); return np.clip(f.astype(np.float32)*5,0,255).astype(np.uint8),m
        if kind=="neg" and d==1: f,m=scene(n); return 255-f,m
    return scene(n)
def draw(im,it,n,wm=None):
    d=n-it["t0"]; a=1.0
    if it["inn"]=="fade": a=min(1,.3+.175*d)
    if it["out"] and n>=it["t1"]-it["out"]: a*=max(0,1-(n-(it["t1"]-it["out"])+1)/(it["out"]+1))
    x,y=it["x"],it["y"]
    if it["slide"]:
        ax,D,TT=it["slide"]; o=D*S*(1-min(d/TT,1))**2.3
        if ax=="x": x+=int(round(o))
        else: y+=int(round(o))
    m=it["m"]; h,w=m.shape; x0,x1=max(x,0),min(x+w,W); m=m[:,x0-x:x1-x]; r=im[y:y+h,x0:x1].astype(np.float32); al=m[...,None]*a
    if it["mode"]=="D": tgt=255-r
    else: tgt=np.float32((255,255,255))
    if wm is not None:
        q=np.zeros((H,W),np.float32); q[WY:WY+WS,WX:WX+WS]=wm; al=al*(1-q[y:y+h,x0:x1,None])
    im[y:y+h,x0:x1]=(r*(1-al)+tgt*al).clip(0,255).astype(np.uint8)
def frame(n):
    im=np.zeros((H,W,3),np.uint8); s,_=shot(n); m=None
    if s[1]!="black":
        f,m=win(n); im[WY:WY+WS,WX:WX+WS]=(f*WM).astype(np.uint8)
    for it in IT:
        if it["t0"]<=n<it["t1"]: draw(im,it,n,m if it["behind"] else None)
    return im
if __name__=="__main__":
    if sys.argv[1]=="still":
        for t in sys.argv[2].split(","): cv2.imwrite(f"rf/st_{t}.png",frame(F(float(t))))
    else:
        a,b,out=int(sys.argv[2]),int(sys.argv[3]),sys.argv[4]
        p=subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","bgr24","-s",f"{W}x{H}","-r","30","-i","-","-vf","scale=out_color_matrix=bt709:out_range=tv","-c:v","libx264","-crf","17","-preset","veryfast","-threads","2","-pix_fmt","yuv420p","-colorspace","bt709","-color_primaries","bt709","-color_trc","bt709",out],stdin=subprocess.PIPE)
        for n in range(a,b): p.stdin.write(frame(n).tobytes())
        p.stdin.close(); p.wait(); print("ok",out,b-a)
