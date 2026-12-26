src=open('fix.py').read().split("R=lambda s")[0];exec(src.replace("m=torch.jit","NET=torch.jit").replace("o=m(","o=NET("))
F=np.load('/tmp/ref_f.npy',mmap_mode='r');rng=np.random.default_rng(5)
# ---- 2 дорожка: линии прямые
c=np.load('/tmp/s2.npy');H_=np.load('/tmp/man.npy')>0;A=cv2.GaussianBlur(cv2.dilate(H_.astype(np.uint8),np.ones((3,3))).astype(np.float32),(0,0),1.5)
g=np.where(H_[...,None],c,c).copy()
def edge(p,q,y):return p[0]+(q[0]-p[0])*(p[1]-y)/(p[1]-q[1])
ref=c.copy();HD=cv2.dilate(H_.astype(np.uint8),np.ones((25,25)))>0
def fitline(p,q,ys):   # уточняю центр и ширину линии по видимым местам
    r=[]
    for y in ys:
        x=edge(p,q,y);w=int(8+18*(y-495)/705);x0=int(x)-w;seg=ref[y,max(0,x0):x0+2*w+1,1]
        if HD[y,max(0,x0):x0+2*w+1].any() or len(seg)<8:continue
        b=np.median(seg);m=seg>b+35
        if m.sum()>=2:k=np.where(m)[0];r.append((y,max(0,x0)+(k[0]+k[-1])/2,k[-1]-k[0]+1,*np.percentile(ref[y,max(0,x0)+k],70,axis=0)))
    r=np.array(r);print(len(r),r[0].round(),r[-1].round());r=r[np.argsort(r[:,0])];r=r[r[:,1]>r[:,2]*.7+3];n=min(25,len(r)//3);a=np.median(r[:n],0);b=np.median(r[-n:],0);lin=lambda k:(lambda y:a[k]+(b[k]-a[k])*(y-a[0])/(b[0]-a[0]))
    K=np.ones(9)/9;sm=lambda v:np.convolve(np.pad(v,4,'edge'),K,'valid');return [np.poly1d(np.polyfit(r[:,0],r[:,1],1)),lin(2)]+[(lambda v:(lambda y:np.interp(y,r[:,0],v)))(sm(r[:,i])) for i in range(3,6)]
hd=g.copy();yy,xx=np.mgrid[0:1280,0:720]
for n,(p,q) in {'A':((8,1200),(298,495)),'B':((522,1200),(334,495)),'C':((718,864),(362,495))}.items():
    f=fitline(p,q,list(range(505,1275)))
    for y in range(500,1140):
        if not H_[y].any():continue
        x=f[0](y);w=max(1.6,f[1](y));lo=int(x-w/2-9-(y-495)/60);hi=int(x+w/2+9+(y-495)/60)
        if hi<3 or lo>716 or not H_[y,max(0,lo):min(720,hi)].any():continue
        lo2,hi2=max(3,lo),min(716,hi);a=c[y,lo2-3:lo2+1].mean(0);b=c[y,hi2-1:hi2+3].mean(0);t=np.linspace(0,1,hi2-lo2)[:,None];tex=rng.normal(0,3,(hi2-lo2,1))
        cl=a*(1-t)+b*t+tex;xs=np.arange(lo2,hi2)
        al=np.clip(w/2-abs(xs-x)+.5,0,1)[:,None]*(.93+.07*rng.random((hi2-lo2,1)));col=np.array([f[2](y),f[3](y),f[4](y)])+rng.normal(0,4)
        cl=cl*(1-al)+col*al;m=H_[y,lo2:hi2];g[y,lo2:hi2][m]=cl[m]
b2=cv2.GaussianBlur(g,(0,0),.6);g=np.where(H_[...,None],b2,g);cv2.imwrite('d02.png',g.clip(0,255).astype(np.uint8))
# ---- 7 камни
g=np.load('/tmp/g7.npy').astype(np.float32);h=np.load('/tmp/h7.npy');t=np.load('/tmp/t7.npy');L0,R0,V=206,536,344
txt=np.zeros((1280,720),bool);txt[336:398,205:515]=True;g[txt]=t[txt]
sky=t.copy()
_l=np.median(g[:,120:185],1)[:,None];_r=np.median(g[:,676:716],1)[:,None];_w=np.clip((np.arange(720)-185)/500,0,1)[None,:,None];sky[:,:]=cv2.GaussianBlur(_l*(1-_w)+_r*_w,(0,0),2)+rng.normal(0,1.2,(1280,720,1))
lum=cv2.GaussianBlur(g.mean(2),(0,0),.8);sl=sky.mean(2)
st=np.zeros((1280,720),np.float32)
for x in range(L0-3,V+1):
    y=np.arange(606,722);d=(sl[606:722,x]-lum[606:722,x])>28;k=np.where(d)[0]
    if len(k)>5:
        # первая непрерывная серия
        r=np.split(k,np.where(np.diff(k)>3)[0]+1);r=max(r,key=len);st[y[r[0]]:y[r[-1]]+1,x]=1
top=[np.where(st[:,x])[0][0] for x in range(300,V)];bot=[np.where(st[:,x])[0][-1] for x in range(300,V)];print('верх',top[0],top[-1],'низ',bot[0],bot[-1])
st[:,V-2:V+12]=st[:,V-3:V-2];st=cv2.GaussianBlur(cv2.morphologyEx(st,cv2.MORPH_OPEN,np.ones((5,5))),(0,0),.9)
mid=(L0+R0)//2;out=g.copy();known=(h==0)|txt;done=known.copy()
# второй камень снизу
f9=np.asarray(F[900]).astype(np.float32);out[590:607,405:522]=f9[590:607,405:522];done[590:607,405:522]=True;print('к2',[np.where(sky[y,405:522].mean(1)-f9[y,405:522].mean(1)>25)[0][[0,-1]]+405 for y in (590,595,600,603,606)])
for y in range(607,622):
    w=36-(y-607)*.9;x=np.arange(405,522);al=np.clip(w-abs(x-463)+.5,0,1)[:,None];src=out[606-(y-607)//2,405:522]*(.93-.015*(y-607));out[y,405:522]=sky[y,405:522]*(1-al)+src*al;done[y,405:522]=True
ss=[q for q in range(210,V-6) if not 226<=q<=314];B_=np.interp(np.arange(720),ss,[np.where(st[:,q]>.5)[0][-1] for q in ss])
def sx(x):
    s=x if x<=mid else R0+L0-x
    return s-34 if s>V-1 else s
for x in range(V-8,R0+4):
    s=sx(x);s=max(0,s)
    col=g[600:730,s].copy();m=st[600:730,s][:,None].copy();
    if x>V-8: m[:,0]*=np.clip(B_[s]-np.arange(600,730),0,1)
    col[113:]=col[105:113].mean(0)
    if x<=V: k=(x-(V-8))/8;m=m*k
    if s>=300:
        d=int(round(615-np.where(st[:,s]>.5)[0][0]));col=np.roll(col,d,0);m=np.roll(m,d,0);m[120:]=0;m[119]*=.5;m[:14]=0
    base=out[600:730,x].copy(); nk=~done[600:730,x];base[nk]=sky[600:730,x][nk]
    if x<=V: base=np.where((h[600:730,x]==0)[:,None],g[600:730,x],sky[600:730,x])
    out[600:730,x]=base*(1-m)+col*m; done[600:730,x]=True
done[540:600,520:]|=(h[540:600,520:]>0)*False
hole=(~done);keep=np.zeros_like(hole);out[hole]=sky[hole]
cv2.imwrite('t7b.png',out.clip(0,255).astype(np.uint8));hh=(hole*255).astype(np.uint8);hh[560:730,380:]=np.where(hole[560:730,380:],0,hh[560:730,380:]);fill(out.clip(0,255).astype(np.uint8),hh,.5,'d07.png')
# ---- 1 бегун: убрать провод и обрывок
c=cv2.imread('c01.png');w=np.zeros((1280,720),np.uint8);cv2.polylines(w,[np.array([[112,612],[140,600],[172,572],[190,560]])],False,255,16);cv2.line(w,(160,606),(182,600),255,12)
cv2.fillPoly(w,[np.array([[352,780],[372,770],[400,900],[375,905],[352,850]])],255);fill(c,w,.7,'c01b.png')
cv2.imwrite('rf/t3.jpg',np.hstack([cv2.imread(n)[400:1280] for n in('d02.png','d07.png','c01b.png')]))
