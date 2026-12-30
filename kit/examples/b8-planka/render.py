# b8 «Высокая планка и плевать на качество» (реф. @tomnoske). Координаты — масштаб 720, вывод 1080×1920, 30 к/с
import json,sys,subprocess,numpy as np,cv2
cv2.setNumThreads(1)
from functools import lru_cache
from scipy.ndimage import gaussian_filter1d
sys.path.insert(0,"/home/claude/reels-temp/tools"); import hbr
from look import PRE,crv,VG
S=1.5; W,H=1080,1920; FD="/home/claude/fonts/"; BD,TH=FD+"NimbusSans-Bold.ttf",FD+"arimo400.ttf"
LIME=(66,236,196); WH=(255,255,255); INK=(24,23,26)
_C=json.load(open("cuts.json")); K=_C["frames"]; SRC=[f for a,b in K for f in range(a,b)]; NF=len(SRC); JA=[0]+[int(x) for x in np.cumsum([b-a for a,b in K])]; J=[0]+[j for j,m in zip(JA[1:],_C.get("main",[1]*len(K))) if m]
WD=json.load(open("fw.json")); F=lambda t:int(round(t*30)); 
def ws(i):   # начало слова; если рядом стык планов — титр меняется ровно на стыке
    f=F(WD[i]["s"]-.03) if i else 0; q=[j for j in J if 0<abs(f-j)<=4]; return q[0] if q else f
exec(open("scene.py").read())
# ---- камера: лицо держится у одной точки, крупность меняется на стыках, внутри плана медленный наезд
T=np.load("trk.npy"); _t={int(r[0]):r for r in T}; NX=np.array([_t[f][1] for f in SRC]); NY=np.array([_t[f][2] for f in SRC]); LIP=np.array([_t[f][3] for f in SRC])
Z=np.zeros(NF); CX=np.zeros(NF); CY=np.zeros(NF)
YN=464
for k,(a,z0,z1) in enumerate(PLANS):   # на каждом стыке нос стоит ровно в одной точке, дальше камера плавно отпускает
    b=PLANS[k+1][0] if k+1<len(PLANS) else NF; m=b-a; u=np.arange(m)/max(1,m-1); Z[a:b]=z0+(z1-z0)*u
    for q,A in ((CX,NX),(CY,NY)):
        v=A[a:b].copy(); s=gaussian_filter1d(v,16,mode="nearest"); w=np.zeros(m)
        ed=[0,m]+[j-a for j in JA if a<j<b]
        for e in sorted(ed):
            for i0,d in ((e,1),(e-1,-1)):
                if 0<=i0<m:
                    L=min(20,m); i=i0+d*np.arange(L); ok=(i>=0)&(i<m)&~np.array([any((min(i0,x)<c<=max(i0,x)) for c in ed if 0<c<m) for x in i]); w0=.5+.5*np.cos(np.pi*np.arange(L)/L); w[i[ok]]=np.maximum(w[i[ok]],w0[ok])
        q[a:b]=s+(v-s)*w
    CY[a:b]=YN-CY[a:b]*Z[a:b]; CX[a:b]=360-CX[a:b]*Z[a:b]
TOPC=np.full(NF,30.); TOPC[J[5]:J[6]]=0   # здесь волосы касаются края в самой съёмке: стену сверху не тянем
CX=np.clip(CX,720*(1-Z),0); CY=np.minimum(np.maximum(CY,1280*(1-Z)),TOPC)
LUT3=np.stack([crv(c) for c in PRE["A"]],1).round().astype(np.uint8)[None]
VG3=np.repeat(VG,3,2); NZ=np.repeat(np.random.default_rng(1).normal(0,1.3,(H+64,W+64,1)).round().astype(np.int16),3,2)
WBG=np.float32((1.022,1.0,.99))
cap=cv2.VideoCapture("B.mp4"); _p=[-9]
def rd(s):
    if s!=_p[0]+1: cap.set(1,s)
    f=cap.read()[1]; _p[0]=s; return f
def head(n):
    z=Z[n]; f=cv2.warpAffine(rd(SRC[n]),np.float32([[S*z,0,S*CX[n]],[0,S*z,S*CY[n]]]),(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
    f=cv2.addWeighted(f,1.3,cv2.GaussianBlur(f,(0,0),1.9),-.3,0); f=cv2.LUT(f,LUT3); return cv2.multiply(f,VG3,dtype=cv2.CV_8U)
def grain(im,n): o=(n*37)%64; q=(n*23)%64; return cv2.add(im,NZ[o:o+H,q:q+W],dtype=cv2.CV_8U)
# ---- текст
def width(t,fn,sz,tr): return hbr.layout(fn,t,sz*S,tr*sz*S)[1]/S
@lru_cache(None)
def txt(t,fn,sz,cx,cy,col,sh,align="c",bl=0.):
    """слово: плотный гротеск, cy — центр строчных; sh — сила тени"""
    tr=-.03 if fn==BD else -.02; w=width(t,fn,sz,tr)
    if w>562 and align=="c": sz=sz*562/w; w=562
    x0=(cx-w/2 if align=="c" else cx)*S; b=(cy+sz*.265)*S; y0=max(0,int(b-sz*S*1.3)); h=int(sz*S*2)
    f,o,_=hbr.masks(fn,t,sz*S,x0,b,W,h,track=tr*sz*S,stroke=sz*S*(.014 if fn==BD else .004),y0=y0); o=np.maximum(f,o)
    if bl: o=cv2.GaussianBlur(o,(0,0),bl*S)
    s=np.clip(cv2.GaussianBlur(o,(0,0),sz*S*.10)*1.2,0,1)*sh; xs=np.where(o.max(0)>.3)[0]; ys=np.where(o.max(1)>.3)[0]
    return y0,o[...,None],s[...,None],np.float32(col),((xs[0]/S,xs[-1]/S,(y0+ys[0])/S,(y0+ys[-1])/S) if len(xs) else None)
def put(im,b,a=1.):
    y,o,s,c,_=b; r=im[y:y+o.shape[0]]; o=o[:len(r)]*a; s=s[:len(r)]*a; q=r*(1-s); r[:]=(q*(1-o)+c*o+.5).clip(0,255).astype(np.uint8)
@lru_cache(None)
def rr(w,h,r):
    q=4; m=np.zeros((h*q,w*q),np.uint8); r*=q; cv2.rectangle(m,(r,0),(w*q-r,h*q),255,-1); cv2.rectangle(m,(0,r),(w*q,h*q-r),255,-1)
    for x,y in ((r,r),(w*q-r-1,r),(r,h*q-r-1),(w*q-r-1,h*q-r-1)): cv2.circle(m,(x,y),r,255,-1)
    return cv2.resize(m,(w,h),interpolation=cv2.INTER_AREA).astype(np.float32)[...,None]/255
def box(im,x,y,w,h,r,col,a=1.):
    x,y,w,h,r=[int(round(v*S)) for v in (x,y,w,h,r)]; m=rr(w,h,r)*a; q=im[y:y+h,x:x+w]; q[:]=(q*(1-m)+np.float32(col)*m+.5).astype(np.uint8)
def plate(im,t,cx,cy,sz,x=None):
    w=width(t,BD,sz,-.03); pw=w+sz*.42; X=cx-pw/2 if x is None else x; box(im,X,cy-sz*.60,pw,sz*1.2,sz*.13,LIME); put(im,txt(t,BD,sz,X+pw/2-w/2,cy+(sz*.09 if t.isupper() else 0),INK,0,"l")); return pw
@lru_cache(None)
def pic(nm): return cv2.imread(f"pin/{nm}.png")
def still(nm,cx,cy,w,u,dz=.06):
    """кадр-картинка: окно шириной w вокруг (cx,cy) в пикселях оригинала, медленный наезд"""
    i=pic(nm); w=w/(1+dz*u); k=W/w; M=np.float32([[k,0,W/2-cx*k],[0,k,H/2-cy*k]]); return cv2.warpAffine(i,M,(W,H),flags=cv2.INTER_AREA if k<1 else cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
def gray(i): g=cv2.cvtColor(i,6); return cv2.cvtColor(g,8)
DARK=np.full((H,W,3),(24,23,26),np.uint8)
def frame(n):
    im=draw(n); im=grain(im,n); return titles(im,n)
if __name__=="__main__":
    if sys.argv[1]=="still":
        for t in sys.argv[2].split(","): cv2.imwrite(f"rf/st_{float(t):05.2f}.png",frame(F(float(t))))
    else:
        a,b,out=int(sys.argv[2]),min(int(sys.argv[3]),NF),sys.argv[4]
        pr=subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","bgr24","-s",f"{W}x{H}","-r","30","-i","-","-vf","scale=out_color_matrix=bt709:out_range=tv","-c:v","libx264","-crf","19","-preset","fast","-threads","1","-pix_fmt","yuv420p","-colorspace","bt709","-color_primaries","bt709","-color_trc","bt709",out],stdin=subprocess.PIPE)
        for n in range(a,b): pr.stdin.write(frame(n).tobytes())
        pr.stdin.close(); pr.wait(); print("ok",out,b-a)
