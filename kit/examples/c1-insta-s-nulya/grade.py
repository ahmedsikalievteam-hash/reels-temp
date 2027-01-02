import cv2,numpy as np,sys,subprocess,glob,re
BW,BH=1440,2560
cv2.setNumThreads(1)
yy,xx=np.mgrid[0:BH//4,0:BW//4].astype(np.float32);u=xx/(BW/4);v=yy/(BH/4)
def g(cx,cy,sx,sy):return np.exp(-(((u-cx)/sx)**2+((v-cy)/sy)**2))[...,None]
# свет как в референсе: слева и снизу темно, за головой тёплый янтарь, справа сверху лампа
BG=np.float32([20,26,33])+g(.60,.15,.46,.25)*np.float32([38,70,104])+g(1.0,.03,.26,.15)*np.float32([48,92,116])+g(.97,.34,.30,.20)*np.float32([14,30,50])+g(.14,.10,.20,.12)*np.float32([12,22,34])
BG*=(1-.55*np.clip((v-.34)/.5,0,1))[...,None]
def box(a,r):return cv2.blur(a,(2*r+1,2*r+1))
def guided(I,p,r,e):
    mI,mp=box(I,r),box(p,r);cov=box(I*p,r)-mI*mp;var=box(I*I,r)-mI*mI;a=cov/(var+e);b=mp-a*mI;return box(a,r)*I+box(b,r)
t=np.linspace(0,1,256)
c=np.clip(t**.94*1.0,0,1);c=np.clip(c-.022*np.sin(2*np.pi*t),0,1)
LUT=np.stack([c*.935,c*.955,c*.985],1);LUT=(np.clip(LUT,0,1)*255).astype(np.float32)
up=lambda a:cv2.resize(a,(BW,BH),interpolation=cv2.INTER_LINEAR)
V=up((1-.50*np.clip((v-.60)/.42,0,1)**1.3-.25*np.clip((np.abs(u-.5)-.28)/.22,0,1)**1.5).astype(np.float32))[...,None]
rs=np.random.RandomState(1);GN=[cv2.GaussianBlur(rs.normal(0,1,(BH,BW)).astype(np.float32),(0,0),1.1)*4.2 for _ in range(4)]
LW=np.float32([.114,.587,.299])
ss=lambda x,a,b:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
FIX=True
_v=np.mgrid[0:1280,0:720].astype(np.float32);_u=_v[1]/720;_w=_v[0]/1280
ZN=ss(_w,.50,.54)*np.maximum(ss(np.abs(_u-.5),.24,.29),ss(_w,.66,.70))
ZW=((_u<.5)&(_w<.66)).astype(np.float32)
ZH=(1-ss(_u,.35,.40))*ss(_w,.28,.31)*(1-ss(_w,.53,.56))
def grade(f,m,k=0,keep=None,gain=1.,fx=None):
    """стена — его же, умножена на карту света (как будто погасили верхний свет); волоски остаются родными.
    f — кадр 1440x2560, m — маска 576x1024"""
    f=f.astype(np.float32);h=cv2.resize(f,(720,1280),interpolation=cv2.INTER_AREA)
    a0=cv2.resize(m,(720,1280),interpolation=cv2.INTER_CUBIC).astype(np.float32)/255;a0=np.clip(a0,0,1)
    ao=a0.copy()
    if keep is not None:ks=cv2.resize(keep,(720,1280));a0=np.maximum(a0,ks)
    w=(cv2.dilate(a0,np.ones((9,9)))<.04).astype(np.float32)
    if FIX and keep is not None:   # кисть в оценку стены не пускать
        z_=h[130:330,10:200].reshape(-1,3);wm=np.median(z_@LW);wc=np.median(z_[:,2]-z_[:,0]);pm=(((h[...,2]-h[...,0])>wc+12)|((h@LW)<.80*wm)).astype(np.uint8);pm=cv2.morphologyEx(pm,cv2.MORPH_OPEN,np.ones((3,3)));pm=cv2.dilate(pm,np.ones((21,21)))*(ZH>.02);w*=1-pm
    q=cv2.resize(h*w[...,None],(90,160),interpolation=cv2.INTER_AREA);wq=cv2.resize(w,(90,160),interpolation=cv2.INTER_AREA)
    n=np.zeros_like(q);d=np.zeros_like(wq)
    for s_,z in((2.5,1.),(8,.02),(30,.0005)):n+=z*cv2.GaussianBlur(q,(0,0),s_);d+=z*cv2.GaussianBlur(wq,(0,0),s_)
    wall=up(n/(d[...,None]+1e-7))
    r=np.clip(f/(wall+1),0,1.10);rl=(r@LW)[...,None]
    if FIX:   # дыры маски между пальцами и за рукой: там рубашка и кожа, а не стена
        rh=cv2.resize(r,(720,1280),interpolation=cv2.INTER_AREA);lh=rh@LW;fg=((lh<.70)|(rh[...,2]-rh[...,0]>.11)).astype(np.uint8)
        fg=cv2.morphologyEx(fg,cv2.MORPH_CLOSE,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(19,19)));fg=cv2.morphologyEx(fg,cv2.MORPH_OPEN,np.ones((5,5)))
        un=((fg>0)|(a0>.5)).astype(np.uint8);inv=(1-un).astype(np.uint8);nn,lb,st,_=cv2.connectedComponentsWithStats(inv);small=np.isin(lb,[q_ for q_ in range(1,nn) if st[q_,4]<5000]).astype(np.uint8)
        ch=rh[...,2]-rh[...,0];mu=cv2.blur(lh,(9,9));sd=np.sqrt(np.maximum(cv2.blur(lh*lh,(9,9))-mu*mu,0))
        wl=((lh>.58)&(ch<.085)&(ch>-.06)&(sd<.10)&(ZW>0)&(keep is None)).astype(np.uint8);wl=cv2.morphologyEx(wl,cv2.MORPH_OPEN,np.ones((4,4)));wl=cv2.GaussianBlur(cv2.dilate(wl,np.ones((7,7))).astype(np.float32),(0,0),1.3)   # просвет со стеной — темнеет вместе со стеной
        fl=cv2.GaussianBlur(np.maximum(fg,small).astype(np.float32),(0,0),1.5)*ZN*(1-wl);a0=np.maximum(a0*(1-wl*ZN),fl)
        if keep is not None:   # кисть над айпадом: покрытие считаем по теплу кожи на белой стене
            hc=cv2.GaussianBlur(ch,(0,0),.8);hl=cv2.GaussianBlur(lh,(0,0),.8);ha=np.clip(np.maximum((hc-.05)/.15,(.88-hl)/.24),0,1)
            b_=cv2.morphologyEx((ha>.5).astype(np.uint8),cv2.MORPH_OPEN,np.ones((7,7)));n_,l_,t_,_=cv2.connectedComponentsWithStats(b_);ok=np.isin(l_,[q_ for q_ in range(1,n_) if t_[q_,4]>400]).astype(np.uint8);ok=cv2.GaussianBlur(cv2.dilate(ok,np.ones((15,15))).astype(np.float32),(0,0),2)
            hf=cv2.GaussianBlur(ha*ok,(0,0),2.2);bn,bl,bt,_=cv2.connectedComponentsWithStats(cv2.morphologyEx((ao>.5).astype(np.uint8),cv2.MORPH_OPEN,np.ones((9,9))));bd=(bl==1+int(np.argmax(bt[1:,4]))).astype(np.uint8);bd[:,:150]=0;na=1-np.clip(cv2.GaussianBlur(cv2.dilate(bd,np.ones((11,11))).astype(np.float32),(0,0),2.5),0,1);nk=1-np.clip(ks*1.6,0,1)
            hs=cv2.GaussianBlur(np.clip((hc-.06)/.14,0,1)*ok,(0,0),2.2);hf=hf*na+hs*(1-na);ha=ss(hf,.26,.90)*ZH;WD=ss(hf,.05,.30)*nk*ZH   # WD — где вычитать белую стену из края пальцев
            RZ=na*ZH*(ks<.02);a0=a0*(1-RZ)+np.minimum(a0,hf)*RZ;fl=np.maximum(fl*(1-RZ),ha);HA=up(ha)[...,None];a0=np.maximum(a0,ha)
    if FIX and keep is not None:
        HF=up(hf)[...,None];de=np.clip((f-(1-HF)*wall)/np.maximum(HF,.3),0,255);w_=up(WD)[...,None];ra=(de+1)/(f+1);fx=(f if fx is None else fx.astype(np.float32))*(1-w_+w_*np.clip(ra,.3,1.))
    bgp=up(BG)*np.clip(rl,0,1.08)*(.55+.45*r/np.maximum(rl,.02)).clip(.5,1.5)     # стена и всё, что на её фоне
    # внутрь силуэта: где между волосками ещё видна белая стена — тоже гасим
    core=cv2.erode((a0>.5).astype(np.uint8),cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(43,43))).astype(np.float32);core=cv2.GaussianBlur(core,(0,0),5)
    A=ss(a0,.42,.94);A=cv2.GaussianBlur(A,(0,0),.8);A=up(A)[...,None];band=1-up(core)[...,None]
    sat=(f[...,2:3]-f[...,0:1]);like=ss(rl,.50,.86)*ss(sat,-6,4)*(1-ss(sat,30,46));A=A*(1-band*like)
    if FIX:A=np.maximum(A,up(fl)[...,None])
    i=np.clip((f if fx is None else fx)*gain,0,255).astype(np.uint8);o=np.stack([LUT[:,j][i[...,j]] for j in range(3)],2)
    y=(o@LW)[...,None];o=y+(o-y)*.90;o*=V if keep is None else V**.45
    # край не светится: к границе силуэт чуть уходит в тень
    o*=1-.30*band*(1-ss(up(cv2.GaussianBlur(a0,(0,0),9))[...,None],.55,1.))
    return np.clip(o*A+bgp*(1-A)+GN[k%4][...,None]*.45*(1-A)+GN[(k+1)%4][...,None]*.25,0,255).astype(np.uint8),A
if __name__=='__main__':
    n=sys.argv[1];c=cv2.VideoCapture(n+'.mp4');M=np.load(sys.argv[2]);a=int(sys.argv[3]);o=[]
    for i in map(int,sys.argv[4:]):
        c.set(1,i);r,f=c.read();x,A=grade(f,M[i-a]);o.append(cv2.resize(x,(540,960),interpolation=cv2.INTER_AREA))
        if len(o)==1:cv2.imwrite('/tmp/cmp/gz.jpg',x[200:1300,300:1200])
    r=cv2.resize(cv2.imread('/tmp/cmp/f/1500.jpg'),(540,960));cv2.imwrite('/tmp/cmp/gr.jpg',np.hstack(o+[r]))
