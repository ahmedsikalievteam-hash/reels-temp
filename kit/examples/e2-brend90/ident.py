import cv2,numpy as np,freetype as FT,sys,os,glob,itertools
from multiprocessing import Pool
def up(t,b):x0,y0,x1,y1=b;return cv2.resize(cv2.imread(f"rf/{t}.png")[y0:y1,x0:x1],None,fx=4,fy=4,interpolation=cv2.INTER_CUBIC).astype(int)
def crop(m,keep=None):
    n,l,s,_=cv2.connectedComponentsWithStats(m.astype(np.uint8));m=np.isin(l,[i for i in range(1,n) if s[i,4]>60])
    y,x=np.where(m);return m[y.min():y.max()+1,x.min():x.max()+1]
a=up("1.0",(50,140,680,186));T1=crop((a[...,2]>200)&(a[...,1]>140)&(a[...,0]<110))
a=up("1.0",(220,410,500,460));T2=crop(a.min(2)>205)
a=up("68.5",(90,172,475,212));T3=crop((a[...,0]>150)&(a[...,1]>150))
a=up("4.6",(300,190,415,270));T4=crop(a.min(2)>190)
TG=dict(title=("How to Build a Diabolically",T1,(600,700,800,900,1000)),sub=("how to build",T2,(400,500,600,700)),timer=("89",T4,(400,500,600,700,800)))
def face(f,ax):
    F=FT.Face(f)
    v=F.get_variation_info().axes;F.set_var_design_coords([ax.get(a.tag,a.default) if a.minimum<=ax.get(a.tag,a.default)<=a.maximum else a.default for a in v]);return F
def ren(F,text,h,W):
    F.set_char_size(int(100*64));F.load_char(text[0] if text[0] in'H8' else 'h',FT.FT_LOAD_NO_HINTING);bb=F.glyph.outline.get_bbox();ph=(bb.yMax-min(bb.yMin,0))/64
    F.set_char_size(int(100*h/ph*64))
    G=[]
    for c in text:
        F.load_char(c,FT.FT_LOAD_NO_HINTING|FT.FT_LOAD_NO_BITMAP|FT.FT_LOAD_RENDER);b=F.glyph.bitmap
        G.append((np.array(b.buffer,np.uint8).reshape(b.rows,b.pitch)[:,:b.width] if b.rows else np.zeros((0,0),np.uint8),F.glyph.bitmap_left,F.glyph.bitmap_top,F.glyph.advance.x/64))
    nat=sum(g[3] for g in G[:-1])+G[-1][1]+G[-1][0].shape[1]-G[0][1]
    tr=(W-nat)/(len(text)-1);asc=max(g[2] for g in G);H=max(g[0].shape[0]-g[2] for g in G)+asc
    im=np.zeros((H,W+4),bool);x=-G[0][1]
    for g,l,t,ad in G:
        if g.size:
            X=int(round(x+l));X=max(0,X);w=min(g.shape[1],W+4-X)
            if w>0:im[asc-t:asc-t+g.shape[0],X:X+w]|=g[:,:w]>127
        x+=ad+tr
    return im[:,:W],tr/h
def job(a):
    f,ax=a;o=[]
    for k,(t,m,ws) in TG.items():
        if ax['wght'] not in ws:continue
        try:
            F=face(f,ax);capref={'title':None}
            H=m.shape[0]
            # высота первой буквы в референсе
            c0=m[:,:max(8,int(m.shape[1]*(.03 if k=='title' else .07 if k=='sub' else .4)))];yy=np.where(c0.any(1))[0];h=yy[-1]-yy[0]+1
            im,tr=ren(F,t,h,m.shape[1]);top=yy[0]-np.where(im[:,:c0.shape[1]].any(1))[0][0]
            best=0
            for d in range(-4,5):
                n=np.zeros_like(m);y=top+d
                s0=max(0,-y);s1=min(im.shape[0],m.shape[0]-y);n[y+s0:y+s1]=im[s0:s1];best=max(best,(n&m).sum()/(n|m).sum())
            o.append((round(best,3),k,os.path.basename(f)[:-4],{q:v for q,v in ax.items()},round(tr,3)))
        except Exception as e:pass
    return o
if __name__=="__main__":
    J=[]
    for f in glob.glob("gf/*.ttf"):
        try:ax=[a.tag for a in FT.Face(f).get_variation_info().axes]
        except Exception:continue
        for w in(400,500,600,700,800,900,1000):
            for op in((14,20,28,32) if 'opsz' in ax else (None,)):
                for wd in((87,100,110) if 'wdth' in ax else (None,)):
                    d={'wght':w}
                    if op:d['opsz']=op
                    if wd:d['wdth']=wd
                    J.append((f,d))
    with Pool(4) as P:R=[x for r in P.map(job,J,chunksize=8) for x in r]
    for k in TG:
        print("==",k)
        for r in sorted([r for r in R if r[1]==k],key=lambda r:-r[0])[:9]:print(r)
