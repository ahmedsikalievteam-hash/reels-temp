# листочки из фотографий исписанной бумаги: чистая бумага + надписи, которые появляются по словам
import cv2,numpy as np
PX=5.763; PV=3.5455
PG={"a":("pg_a.jpg",PX,0),"d":("pg_d.jpg",PX,644),"f":("pg_f.jpg",PX,1288),"h":("pg_h.jpg",PX,1932),"p":("pg_prof.jpg",PV,0)}
_c={}
def page(k):
    if k in _c: return _c[k]
    i=cv2.imread("pin/"+PG[k][0]); s=cv2.resize(i,None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA); f=s.astype(np.float32)
    bg=cv2.resize(cv2.medianBlur(cv2.resize(s,None,fx=.125,fy=.125,interpolation=cv2.INTER_AREA),31),(s.shape[1],s.shape[0]),interpolation=cv2.INTER_LINEAR).astype(np.float32)
    dk=(bg-f).mean(2); pu=(f[...,0]+f[...,2])/2-f[...,1]-((bg[...,0]+bg[...,2])/2-bg[...,1]); m=((dk>58)|((pu>12)&(dk>28))).astype(np.uint8); m=cv2.morphologyEx(m,cv2.MORPH_OPEN,np.ones((3,3),np.uint8))
    n,lb,st,ct=cv2.connectedComponentsWithStats(m,connectivity=8); keep=[j for j in range(1,n) if st[j,4]>60]
    _c[k]=(s,lb,st,ct,keep); return _c[k]
def clean(c,d,key):
    """бумага без надписи: LaMa по маске маркера, считается один раз и лежит в pin/clean"""
    import os; p=f"pin/clean/{key}_{c.shape[1]}x{c.shape[0]}.png"
    if os.path.exists(p): return cv2.imread(p)
    import torch; from torch.jit._serialization import load
    global _L
    try: _L
    except NameError: torch.set_num_threads(4); _L=load("/home/claude/models/big-lama.pt",map_location="cpu").eval()
    h,w=c.shape[:2]; m=(d>.03).astype(np.uint8); m=cv2.dilate(m,np.ones((7,7),np.uint8)); H,W=-(-h//8)*8,-(-w//8)*8
    C=cv2.copyMakeBorder(c,0,H-h,0,W-w,cv2.BORDER_REFLECT); M=cv2.copyMakeBorder(m,0,H-h,0,W-w,cv2.BORDER_REFLECT)
    with torch.no_grad(): o=_L(torch.from_numpy(C[...,::-1].copy()).permute(2,0,1)[None].float()/255,torch.from_numpy(M)[None,None].float())
    o=(o[0].permute(1,2,0).numpy()[...,::-1]*255).clip(0,255)[:h,:w]; rng=np.random.default_rng(4); o=o+rng.normal(0,1.6,o.shape[:2])[...,None]*m[...,None]
    a=cv2.GaussianBlur(m.astype(np.float32),(0,0),1.2)[...,None]; a=np.maximum(a,m[...,None]); o=(c*(1-a)+o*a).clip(0,255).astype(np.uint8); os.makedirs("pin/clean",exist_ok=True); cv2.imwrite(p,o); return o
class Foto:
    """pg, окно (x0,y0,x1,y1) в координатах просмотра; rows: [(кадр, (x0,y0,x1,y1))] — что когда появляется; drop — что стереть"""
    def __init__(s,pg,win,w,rows,drop=(),ex=(),pad=0):
        s.pg,s.win,s.w,s.rows,s.drop,s.ex,s.pad=pg,win,w,rows,drop,ex,pad; x0,y0,x1,y1=win; s.w0=w-pad; s.h=round(s.w0*(y1-y0)/(x1-x0),1); s.L=None
    def prep(s):
        S=1.5; im,lb,st,ct,keep=page(s.pg); _,K,off=PG[s.pg]; q=lambda x,y:((x-off)*K/2,y*K/2); x0,y0=map(int,q(*s.win[:2])); x1,y1=map(int,q(*s.win[2:])); c=im[y0:y1,x0:x1]; L=lb[y0:y1,x0:x1]
        al=np.isin(L,keep).astype(np.uint8); d=cv2.dilate(al,cv2.getStructuringElement(2,(25,25))); w=(1-d).astype(np.float32)[...,None]; cf=c.astype(np.float32)
        W,H=round(s.w0*S),round(s.h*S); out=lambda a:cv2.resize(a,(W,H),interpolation=cv2.INTER_AREA)
        near={}   # компонент -> строка
        def rowof(j):
            cx,cy=ct[j]; 
            for r in s.drop:
                a,b=q(r[0],r[1]); e,f=q(r[2],r[3])
                if a<=cx<=e and b<=cy<=f: return -2
            for i,(n,r) in enumerate(s.rows):
                a,b=q(r[0],r[1]); e,f=q(r[2],r[3])
                if a<=cx<=e and b<=cy<=f: return i
            return -1
        s.F=out(c).astype(np.float32); s.P=clean(out(c),out(d.astype(np.float32)),'%s_%d_%d'%(s.pg,s.win[0],s.win[1])).astype(np.float32); M=[np.zeros(al.shape,np.uint8) for _ in s.rows]; lost=0
        for j in np.unique(L[al>0]):
            r=rowof(j)
            if r>=0: M[r][L==j]=1
            elif r==-1: lost+=int(st[j,4]>400)
        s.M=[np.clip(cv2.GaussianBlur(out(cv2.dilate(m,np.ones((9,9),np.uint8)).astype(np.float32)),(0,0),.7)*1.15,0,1)[...,None] for m in M]; s.lost=lost; s.L=True
        if s.pad:   # справа добавлена полоса той же чистой бумаги
            k=round(s.w*S)-W; z=s.P[:,-k:][:,::-1].copy(); s.P=np.concatenate([s.P,z],1); s.F=np.concatenate([s.F,z],1); s.M=[np.concatenate([m,np.zeros((H,k,1),np.float32)],1) for m in s.M]
        # бумага нейтрально-серая, как у автора, маркер явно фиолетовый
        md=np.median(s.P.reshape(-1,3),0); gn=np.float32((177,179,186))/md
        def tone(a):
            L=a.mean(2,keepdims=True); k=np.clip((150-L)/85,0,1)*np.clip(((a[...,:1]+a[...,2:])/2-a[...,1:2]-1)/8,0,1); return a*(gn*(1-k)+k)+k*np.float32((24,-7,12))
        s.P,s.F=tone(s.P),tone(s.F)
    def at(s,n):
        if s.L is None: s.prep()
        o=s.P.copy()
        for (n0,_),m in zip(s.rows,s.M):
            if n>=n0: o=o*(1-m)+s.F*m
        o=np.clip(o,0,255).astype(np.uint8)
        for n0,cx,cy,rx,ry in s.ex:
            if n>=n0: o=dashes(o,cx,cy,rx,ry)
        return o
def dashes(o,cx,cy,rx,ry):
    S=1.5; q=3; h,w=o.shape[:2]; m=np.zeros((h*q,w*q),np.uint8); N=max(14,int((rx+ry)/10))
    for i in range(N):
        a=np.linspace(2*np.pi*i/N,2*np.pi*(i+.56)/N,8); P=np.int32(np.stack([(cx+rx*np.cos(a))*S*q,(cy+ry*np.sin(a))*S*q],1)); cv2.polylines(m,[P],False,255,int(8.2*S*q),cv2.LINE_AA)
    m=cv2.resize(m,(w,h),interpolation=cv2.INTER_AREA).astype(np.float32)[...,None]/255; return (o*(1-m)+255*m).astype(np.uint8)
