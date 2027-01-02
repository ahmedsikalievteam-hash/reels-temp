# b3 «7 фраз»: base.mp4 (нарезка) → планы по таблице, хук с вырезанным Ахмедом, таблица, субтитры по слову
import json,sys,subprocess,numpy as np,cv2,re
sys.path.insert(0,"fontrev"); import hbr
from functools import lru_cache
S=1.5; W,H=1080,1920; FT_="fonts_try/"
K=json.load(open("cuts.json"))["frames"]; F=json.load(open("face.json")); FW=json.load(open("fw.json"))
NF=sum(b-a for a,b in K); TK=1.1; TX0=360*(1-1.1); TYO=124-170.6*1.1      # ×1.1; таблица выше на 45 px (голова крупнее, чем у автора)
SUBY=1068; SUBH=1118; TOP=46
HOOK_END=4.10
WI,ME,CL=1.10,1.17,1.25
T=lambda t: t+(2/30 if t>=35.3 else 0)-(7/30 if t>=68.5 else 0)-(2/30 if t>=85.05 else 0)   # время v1.0 → новое
SH=[(T(t),z) for t,z in [(0,WI),(1.00,ME),(2.72,CL),(4.10,WI),(4.70,ME),(5.55,CL),(6.60,WI),(7.80,CL),(9.07,ME),(10.80,WI),(14.80,ME),(17.45,CL),(19.53,WI),(22.30,CL),(26.70,ME),(29.70,CL),(31.43,WI),(35.33,ME),(37.75,CL),(38.67,WI),(45.10,ME),(48.00,CL),(48.93,WI),(56.47,ME),(61.30,CL),(62.77,WI),(66.30,ME),(68.68,WI),(72.83,ME),(76.87,CL),(78.63,WI),(80.95,ME),(85.07,WI),(89.18,ME),(95.02,CL)]]
PUSH=[(10.80,14.80,.035),(T(68.68),T(72.83),.04)]
ROWS=[("я на вас не давлю",7.84,"это не для всех",9.76),("если решишь…",17.48,"когда будем работать",15.48),("извини, не получится",29.74,"вот что я могу",27.50),("что там дальше?",37.78,"следующий шаг такой",35.94),("я не уверен",48.05,"уточню и вернусь",45.89),("извини, что отвлекаю",61.34,"подумал о тебе",57.34),("дай знать",76.90,"давай в четверг в 2",73.62)]
ROWS=[(a,T(b),c,T(d)) for a,b,c,d in ROWS]
SAVE=(10.9,13.9)
# --- геометрия по кускам
_b=[0]
for x,y in K: _b.append(_b[-1]+y-x)
def _sn(t):   # смена плана рядом со склейкой — ровно на склейку
    f=int(round(t*30)); c=min(_b,key=lambda v:abs(v-f)); return (c if abs(c-f)<=3 else f)/30
SH=[(_sn(t),z) for t,z in SH]; PUSH=[(_sn(a),_sn(b),d) for a,b,d in PUSH]
seg=[];o=0; FS=json.load(open("face_src.json"))
for a,b in K:
    n=b-a; cutsf=sorted({o,o+n}|{int(round(t*30)) for t,_ in SH if o<int(round(t*30))<o+n})
    for p,q in zip(cutsf,cutsf[1:]):
        sa,sb=a+p-o,a+q-o; pad=0
        while True:
            c=[x for x in FS if sa-pad<=x[0]<sb+pad]; L=[x[2][0] for x in c if x[2]]
            if len(c)>1 and L: break
            pad+=6
        seg.append((p,q,float(np.percentile([x[1] for x in c],6)),float(np.median(L))))
    o+=n
def shot(t):
    s=[z for tt,z in SH if tt<=t+1e-6][-1]
    for a,b,d in PUSH:
        if a<=t<b: s+=d*(t-a)/(b-a)
    return s
def mat(n):
    t=n/30; z=shot(t+.004); _,_,cap,nose=[s for s in seg if s[0]<=n<s[1]][0]
    tgt=495 if t<HOOK_END else 432+(z-WI)*40
    tx=float(np.clip(360-nose*z,720-720*z,0)); ty=max(tgt-cap*z,1280-1280*z)
    return np.float32([[z*S,0,tx*S],[0,z*S,ty*S]]),z
# --- слои: (x0,y0,alpha,premult rgb)
def text(path,t,size,x,base,col,stroke=0,black=(0,0,0),sa=1.0,center=False,wsp=0,shadow=None):
    words=t.split(" ") if wsp else [t]; lay=[];xx=x
    if center: xx=x-hbr.layout(path,t,size)[1]/2
    y0=int((base-size*1.2)*S); h=int(size*1.9*S); 
    A=np.zeros((h,W),np.float32);O=A.copy()
    for w in words:
        f,o,wd=hbr.masks(path,w,size*S,xx*S,base*S,W,h,stroke=stroke*S,y0=y0); A=np.maximum(A,f);O=np.maximum(O,o); xx+=wd/S+hbr.layout(path," ",size)[1]+wsp
    a=A[...,None]; oo=np.maximum(O*sa,A)[...,None]; rgb=a*np.float32(col)
    al=oo
    if shadow:
        sg,dy,op=shadow; sh=cv2.GaussianBlur(np.roll(np.maximum(O,A),int(round(dy*S)),0),(0,0),sg*S)[...,None]*op; al=oo+(1-oo)*np.clip(sh,0,1)
    return (0,y0,al.astype(np.float32),rgb.astype(np.float32),xx-(0 if center else 0))
def put(fr,l):
    x0,y0,a,c=l[:4]; r=fr[y0:y0+a.shape[0],x0:x0+a.shape[1]]; r[:]=np.clip(r*(1-a)+c+.5,0,255).astype(np.uint8)
def merge(ls):
    A=np.zeros((H,W,1),np.float32);C=np.zeros((H,W,3),np.float32)
    for x0,y0,a,c,*_ in ls: A[y0:y0+a.shape[0]]=a+A[y0:y0+a.shape[0]]*(1-a); C[y0:y0+a.shape[0]]=c+C[y0:y0+a.shape[0]]*(1-a)
    ys=np.where(A.max((1,2))>0)[0]; y0,y1=ys[0],ys[-1]+1; return (0,y0,A[y0:y1],C[y0:y1])
BGR=lambda h:(int(h[4:6],16),int(h[2:4],16),int(h[0:2],16))
CREAM,RED,GRN,WHT=BGR("FCF4BD"),BGR("F14954"),BGR("86EE36"),(255,255,255)
M8,M7,M5,SHN=FT_+"Montserrat-800.ttf",FT_+"Montserrat-700.ttf",FT_+"Montserrat-500.ttf",FT_+"ShantellSans-700-I100.ttf"
title=merge([text(M8,t,54.4,360,b,CREAM,center=True,shadow=(5,1,.55)) for t,b in zip(["7 ФРАЗ, КОТОРЫЕ","НЕЛЬЗЯ ГОВОРИТЬ,","ЕСЛИ ПРОДАЁШЬ"],[218.7,281,343.3])])
strip=cv2.imread("img/strip.png")
def line(x0,y0,x1,y1):
    SSs=8; A=np.zeros((H,W,1),np.float32); a=np.zeros((H,W),np.float32)
    X0,X1,Y0,Y1=[v*S for v in (x0,x1,y0,y1)]
    cx=np.clip(np.minimum(np.arange(W)+1,X1)-np.maximum(np.arange(W),X0),0,1); cy=np.clip(np.minimum(np.arange(H)+1,Y1)-np.maximum(np.arange(H),Y0),0,1)
    A[...,0]=np.outer(cy,cx); return (0,0,A,A*np.float32(WHT))
OUT=1.1
X=lambda x:360+(x-360.2)*TK
Y=lambda y:124+(y-170.6)*TK
def table(state):
    ls=[line(X(137.3),Y(209)-1,X(631.9),Y(209)+1),line(359,Y(170.6),361,Y(444.6)),text(M7,"любитель",32*TK,X(137.2),Y(198.7),WHT,1.25),text(M7,"профи",32*TK,X(372.1),Y(198.7),WHT,1.25)]
    for k,(r,_,g,_) in enumerate(ROWS):
        b=Y(235.6+32.6*k)
        if state[k][0]: ls.append(text(SHN,r,17*TK,X(137.5),b,RED,.5,wsp=3))
        if state[k][1]: ls.append(text(SHN,g,17*TK,X(372),b,GRN,.5,wsp=3))
    if state[-1]: ls.append(text(SHN,"сохрани",21*TK,535,446,WHT,1.2))
    return merge(ls)
@lru_cache(8)
def tab(state): return table(state)
# --- субтитры
FIX={"все":"всё","ведет":"ведёт","дает":"даёт","чем":"чем","карта":"КАРТА","продаешь":"продаёшь"}
def subs():
    out=[];i=0
    while i<len(FW):
        w=FW[i]; t=w["w"]; e=w["e"]
        if t in("что","чего") and i+1<len(FW) and FW[i+1]["w"]=="то" and FW[i+1]["s"]-w["s"]<.35 and (t=="чего" or (i and FW[i-1]["w"]=="ты" and w["s"]<5)): t+="-то"; e=FW[i+1]["e"]; i+=1
        out.append([w["s"],e,FIX.get(t,t)]); i+=1
    a=np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i","base.wav","-ac","1","-ar","16000","-f","s16le","-"],capture_output=True).stdout,np.int16).astype(np.float32)/32768
    m=len(a)//80; E=20*np.log10(np.sqrt((a[:m*80].reshape(m,80)**2).mean(1))+1e-9); joins=[s[0]/30 for s in seg]
    for j,s in enumerate(out):   # после паузы — по началу голоса
        k0=int((s[0]-.10)*200); q=E[max(k0-8,0):k0+4] 
        if j==0 or (s[0]-out[j-1][1]>.12 and q.min()<-44):
            k=max(k0,0)
            while k<int((s[0]+.25)*200) and not (E[k]>-42 and E[k:k+5].min()>-46): k+=1
            if k<int((s[0]+.25)*200): s[0]=k/200
        c=[x for x in joins if s[0]-.02<x<s[0]+.10]
        if c and s[0]<c[0]: s[0]=c[0]
    for x,y in zip(out,out[1:]):   # каждое слово видно не меньше 3 кадров
        if y[0]<x[0]+.1: y[0]=x[0]+.1
    return out
SUB=subs(); json.dump([{"t":round(s[0],3),"text":s[2]} for s in SUB],open("subs.json","w"),ensure_ascii=False,indent=0)
@lru_cache(64)
def subl(t,y): return merge([text(M5,t,33.3,360,y,WHT,1.15,sa=.45,center=True,shadow=(2.2,.7,1.0))])
MASK=np.load("mask.npy",mmap_mode="r")
DITH=np.random.default_rng(1).random((H,W,1),dtype=np.float32)   # дизеринг, чтобы градиент не полосил
def alpha(n,f):
    p=1-MASK[n].astype(np.float32)/255
    g=cv2.ximgproc.guidedFilter(f,p,6,60); g=np.clip((g-.56)/.36,0,1)
    b=(p>.5).astype(np.uint8); c,l,st,_=cv2.connectedComponentsWithStats(b); 
    keep=np.isin(l,[i for i in range(1,c) if st[i,4]>2500]).astype(np.uint8); return g*cv2.dilate(keep,np.ones((9,9),np.uint8))
# верх стены уходит в тень (как тёмный фон у автора), лицо не трогает
_u=np.clip((np.arange(H,dtype=np.float32)[:,None,None]/S-290)/(700-290),0,1); _s=_u**3*(_u*(6*_u-15)+10)
_c=np.float32((1.15,1.0,.88)); DARK=(.07+.93*_s)*(_c+(1-_c)*_s); DH=int(700*S)
def frame(n,f):
    t=n/30; M,z=mat(n); M2=M.copy(); M2[1,2]+=TOP*z*S
    im=cv2.warpAffine(f[TOP:],M2,(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT_101)
    im[:DH]=(im[:DH]*DARK[:DH]+DITH[:DH]).clip(0,255).astype(np.uint8)
    if t<HOOK_END-1e-6:
        a=cv2.warpAffine(alpha(n,f),M,(W,H),flags=cv2.INTER_LINEAR,borderValue=0)[530:1160,:,None]
        im[530:1160]=(im[530:1160]*a+strip*(1-a)).astype(np.uint8)
        put(im,title)
    else:
        st=tuple((t>=r[1]-1e-6,t>=r[3]-1e-6) for r in ROWS)+(SAVE[0]<=t<SAVE[1],); put(im,tab(st))
    c=[s for s in SUB if s[0]<=t+1e-6]
    if c:
        s=c[-1]; nx=SUB[SUB.index(s)+1][0] if s is not SUB[-1] else 1e9
        if t<max(s[1]+.35,min(nx,s[1]+.35)): put(im,subl(s[2],SUBH if t<HOOK_END-1e-6 else (1102 if t>=_sn(T(89.18))-1e-6 else SUBY)))
    return im
if __name__=="__main__":
    cap=cv2.VideoCapture("base.mp4")
    if sys.argv[1]=="still":
        for t in [float(x) for x in sys.argv[2].split(",")]:
            n=int(round(t*30)); cap.set(cv2.CAP_PROP_POS_FRAMES,n); cv2.imwrite(f"rf/st_{t}.png",frame(n,cap.read()[1]))
    else:
        a,b,out=int(sys.argv[2]),int(sys.argv[3]),sys.argv[4]; cap.set(cv2.CAP_PROP_POS_FRAMES,a)
        p=subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","bgr24","-s",f"{W}x{H}","-r","30","-i","-","-c:v","libx264","-crf","18","-preset","veryfast","-threads","2","-pix_fmt","yuv420p",out],stdin=subprocess.PIPE)
        for n in range(a,b): p.stdin.write(frame(n,cap.read()[1]).tobytes())
        p.stdin.close(); p.wait(); print("ok",out,b-a)
