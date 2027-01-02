import json,subprocess as sp,numpy as np,cv2,sys,os,re
from PIL import Image,ImageDraw,ImageFont
W,H,SR,S,Q=1080,1920,48000,1.5,3
f30=lambda t:int(round(t*30));SRC='orig/orig.mov'
K=json.load(open('cuts.json'));FR=np.array([f for a,b in K for f in range(a,b)]);N=len(FR);TOT=N/30;FC=np.concatenate([np.load(f'_f{p}.npy') for p in(0,1,2)])
st=np.cumsum([0]+[b-a for a,b in K])          # начало каждого куска в готовом ролике, кадры
def out(src):                                  # кадр готового ролика по времени исходника
    for q,(a,b) in enumerate(K):
        if src*30<a:return int(st[q])
        if src*30<b:return int(st[q]+round(src*30)-a)
    return N
# ---------- обложки ----------
DUR=json.load(open('dur.json'))
INT=lambda z,w=650,op=28:(lambda f:(f.set_variation_by_axes([op,w]),f)[1])(ImageFont.truetype('/home/claude/fonts/inter.ttf',int(round(z))))
CW,CH=486,272;CX0=(720-CW)/2;CY0=float(os.environ.get('CY',808))
def card(n):
    im=cv2.imread(f'cards/{n}.png');w,h=int(CW*S*2),int(CH*S*2);im=cv2.resize(im,(w,h),interpolation=cv2.INTER_AREA if im.shape[1]>w else cv2.INTER_CUBIC);p=Image.fromarray(im[...,::-1])
    if n in DUR:
        d=ImageDraw.Draw(p);f=INT(12.6*S*2,600,14);b=d.textbbox((0,0),DUR[n],font=f,anchor='ls');tw=b[2]-b[0];x1,y1=w-8*S*2,h-7*S*2;x0,y0=x1-tw-11*S*2,y1-18*S*2;d.rounded_rectangle((x0,y0,x1,y1),5*S*2,fill=(12,12,14));d.text(((x0+x1)/2,(y0+y1)/2),DUR[n],font=f,fill='white',anchor='mm')
    m=Image.new('L',(w,h),0);ImageDraw.Draw(m).rounded_rectangle((0,0,w-1,h-1),14*S*2,fill=255)
    a=np.asarray(p.resize((w//2,h//2),Image.LANCZOS))[...,::-1].astype(np.float32);return a,np.asarray(m.resize((w//2,h//2),Image.LANCZOS)).astype(np.float32)[...,None]/255
# что и когда: (кусок, пункт, обложка)
IT=['Скриншоты в воздухе','Россыпь фоток','Рваный коллаж','Кино-минимализм','Чёрно-белый скетч','Взрыв','Кадр за рулём','Разворот журнала','Иконки вразброс','Предмет + стрелка','Текст над головой','Кадр сбоку']
IS=[out(t) for t in(14.37,21.3,24.57,36.3,39.37,51.3,66.57,70.7,74.83,78.93,87.57,89.27)];SAVE=out(92.77);CTA=out(107.3)
CS=[]
IS[0]=0
CS+=[(0,'float'),(IS[1],'dump'),(IS[2],'ripped2'),(IS[3],'cine'),(IS[4],'sketch'),(IS[5],'hack'),(IS[6],'car'),(IS[7],'spread'),(IS[8],'stop'),(IS[9],'poison'),(out(83.0),'youth'),(IS[10],'bots'),(IS[11],'side')]
CC={n:card(n) for _,n in CS};print('обложки',[(round(k/30,2),n) for k,n in CS],'сохрани',SAVE/30,'призыв',CTA/30)
# ---------- текст ----------
WS=.80
def wd(txt,f):return f.getlength(txt)-txt.count(' ')*f.getlength(' ')*(1-WS)
def ink(txt,f,x,y,anchor,w=W,h=int(360*S)):
    im=Image.new('L',(w*Q,h*Q));d=ImageDraw.Draw(im);L=wd(txt,f);X=x*S*Q-(L/2 if anchor[0]=='m' else L if anchor[0]=='r' else 0);cap=f.getbbox('Н',anchor='ls');Y=y*S*Q-cap[1]/2;
    for p in txt.split(' '):d.text((X,Y),p,font=f,fill=255,anchor='ls');X+=f.getlength(p)+f.getlength(' ')*WS
    return np.asarray(im.resize((w,h),Image.BOX)).astype(np.float32)/255
TITLE='12 обложек, которые нужны тебе в 2027';z=40.
while wd(TITLE,INT(z*S*Q,680,32))/S/Q>606:z-=.1
ZT=z;ZI=24.9;Y0,PI=155.,31.2;NX,TX=(100,414),(109,423)
wl=[INT(ZI*S*Q,650,28).getlength(t)/S/Q for t in IT];print('заголовок',round(ZT,1),'пункты',ZI,'ширины',[round(w) for w in wl],'края',78,round(max(TX[1]+w for w in wl[6:])))
BASE=ink(TITLE,INT(ZT*S*Q,680,32),360,101,'mm')
for q in range(12):BASE=np.maximum(BASE,ink(f'{q+1}.',INT(ZI*S*Q,650,28),NX[q//6],Y0+PI*(q%6),'rm'))
ITM=[ink(t,INT(ZI*S*Q,650,28),TX[q//6],Y0+PI*(q%6),'lm') for q,t in enumerate(IT)]
XR=[(np.where(m.max(0)>.02)[0][[0,-1]]) for m in ITM]
ORG=np.array((82,158,243),np.float32);WHT=np.array((255,255,255),np.float32)
def put(fr,A,col,sh=.42,y=0,al=1.):
    """белый/оранжевый текст с мягкой тенью"""
    h=A.shape[0];r=fr[y:y+h].astype(np.float32);s=np.clip(cv2.GaussianBlur(A,(0,0),5)*.9+cv2.GaussianBlur(A,(0,0),2)*.5,0,1)*sh;r=r*(1-s[...,None]*al);A=A[...,None]*al;fr[y:y+h]=(r*(1-A)+col*A+.5).clip(0,255).astype(np.uint8)
# субтитры призыва
TX2='''Сохрани это видео, | потому что оно тебе | реально пригодится. | Если ты хочешь понять, | почему на одну | обложку нажимают, | а другую | пролистывают нафиг, | то это на самом деле | объясняет человек, | который ведёт больше | 100{ста} каналов на Ютубе. | Он записал об этом | целый ролик. | Я перевёл его | на русский язык | и сделал конспект. | Его читать | максимум 7{семь} минут. | И ещё 4{четыре} таких же | конспекта. | Поэтому просто напиши | мне слово «ГАЗ» | в комментариях, | и я скину тебе | все их бесплатно.'''
env=np.load('env5.npy')
def on(t):
    k=int(t*200)
    if env[max(0,k-12):k+1].max()>-44 and env[k:k+8].min()>-50:return t
    for q in range(max(0,k-10),k+60):
        if env[q]>-44:return q/200
    return t
WD=[w for w in json.load(open('g_raw.json')) if w['s']>92.5 and any(a/30-.13<=w['s'] and w['e']<=b/30+.25 for a,b in K)];nz=lambda x:x.lower().strip(',.?!«»:—').replace('ё','е');CHK=[];i=0
for ch in TX2.split('|'):
    ch=ch.strip();i0=i
    for t in ch.split():
        m=re.search(r'\{(.+?)\}',t);p=m[1] if m else nz(t);assert p==WD[i]['w'].replace('ё','е'),(ch,p,WD[max(0,i-3):i+3]);i+=1
    CHK.append([out(on(WD[i0]['s'])),re.sub(r'\{.+?\}','',ch)])
assert i==len(WD),WD[i:]
for c_ in CHK:
    g=[int(s) for s in st if 0<=c_[0]-s<=3]
    if g:c_[0]=g[0]
CHK[0][0]=SAVE;SUB=[(a,CHK[q+1][0] if q+1<len(CHK) else N+9,t) for q,(a,t) in enumerate(CHK)];print('титры короче 0,3 с',[(t,round((b-a)/30,2)) for a,b,t in SUB if b-a<9])
SY=float(os.environ.get('SY',848));ZS=37.
LS={}
for _,_,t in SUB:
    f=INT(ZS*S*Q,650);a=ink(t,f,360,40,'mm',h=int(80*S));o=None
    if 'ГАЗ' in t:
        L=f.getlength(t)/S/Q;x0=360-L/2+f.getlength(t[:t.index('«')])/S/Q;o=ink('«ГАЗ»',f,x0,40,'lm',h=int(80*S));a=ink(t[:t.index('«')],f,360-L/2,40,'lm',h=int(80*S))
    LS[t]=(a,o)
print('титр макс',round(max(INT(ZS*S*Q,650).getlength(t)/S/Q for _,_,t in SUB)))
json.dump([dict(t=round(a/30,3),text=t) for a,b,t in SUB],open('subs.json','w'),ensure_ascii=False);json.dump([dict(t=round(k/30,3),item=t) for k,t in zip(IS,IT)]+[dict(t=round(k/30,3),card=n) for k,n in CS],open('items.json','w'),ensure_ascii=False)
# закладка
MY=205;MW,MH=int(220*S),int(260*S)
def bookmark(fr,k,al):
    """как у автора: белый контур светится, снизу подъезжает голубой круг-«касание», нажимает — значок пружинит и заливается белым; потом круг гаснет"""
    w,h,q=MW,MH,3;sc=1-.10*np.exp(-((k-17)/1.5)**2)+.03*np.exp(-((k-21)/2)**2);cx,cy=w*q/2,h*q/2;bw,bh=56*S*q*sc,78*S*q*sc;x0,x1,y0,y1=cx-bw/2,cx+bw/2,cy-bh/2,cy+bh/2;r=6*S*q*sc;lw=4.6*S*q*sc
    P=[(x0,y0),(x1,y0),(x1,y1),(cx,y1-bh*.28),(x0,y1)];I=[(cx+(x-cx)*(1-2*r/bw),cy+(y-cy)*(1-2*r/bh)) for x,y in P];F=Image.new('L',(w*q,h*q));d=ImageDraw.Draw(F);d.polygon(I,fill=255);d.line(I+[I[0],I[1]],fill=255,width=int(2*r),joint='curve')
    for x,y in I:d.ellipse((x-r,y-r,x+r,y+r),fill=255)
    F=np.asarray(F);e=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(int(2*lw)//2*2+1,)*2);L=F-np.minimum(F,cv2.erode(F,e));u=np.clip(k/14,0,1);u=1-(1-u)**2.4;R=28*S*q*sc;ox,oy=cx+10*S*q*(1-u),y0+bh*.735+46*S*q*(1-u)
    yy,xx=np.mgrid[:h*q,:w*q].astype(np.float32);C=np.clip((R-np.hypot(xx-ox,yy-oy))/(2*q)+.5,0,1)*.9*np.clip((40-k)/8,0,1)
    dn=lambda z:cv2.resize(z.astype(np.float32),(w,h),interpolation=cv2.INTER_AREA)[...,None];F,L,C=dn(F)/255,dn(L)/255,dn(C);wt=float(k>=18);B=np.clip(L+(F-L).clip(0)*wt,0,1)
    x,y=(W-w)//2,int(MY*S-h/2);a=fr[y:y+h,x:x+w].astype(np.float32);gw=np.clip(cv2.GaussianBlur(B,(0,0),11)[...,None]*1.25+cv2.GaussianBlur(C,(0,0),12)[...,None]*0,0,.72);gw=gw if wt else .72*np.exp(-cv2.distanceTransform((L[...,0]<.5).astype(np.uint8),cv2.DIST_L2,5)/15)[...,None]      # до нажатия контур светится широко, как у автора
    gb=cv2.GaussianBlur(C,(0,0),10)[...,None]*.35;z=a*(1-gw)+np.array((245,240,235),np.float32)*gw;z=z*(1-gb)+np.array((225,150,70),np.float32)*gb
    z=z*(1-C)+np.array((206,148,74),np.float32)*C;z=z*(1-B)+255*B;ov=C*B*wt;z=z*(1-ov*.9)+np.array((255,210,134),np.float32)*ov*.9;ln=C*L*(1-wt)*.35;z=z*(1-ln)+np.array((255,205,140),np.float32)*ln
    fr[y:y+h,x:x+w]=(a*(1-al)+z*al+.5).clip(0,255).astype(np.uint8)
# ---------- концовка: ролик, конспект, пять конспектов (Ахмед, 02.01: «показать их там») ----------
def stm(w):return next(a for a,_,t in SUB if t.startswith(w))
E1,E2,E3,E4,E5,E6,E7,E8=[stm(w) for w in('объясняет','Он записал','Я перевёл','и сделал','Его читать','И ещё','Поэтому','и я скину')]
def spic(im,wpx,rad,lab=None,edge=0):
    """картинка нужной ширины (в 720) с круглыми углами; храним в 1,5 раза крупнее вывода"""
    q=1.5*S;w=int(wpx*q);h=int(w*im.shape[0]/im.shape[1]);im=cv2.resize(im,(w,h),interpolation=cv2.INTER_AREA if w<im.shape[1] else cv2.INTER_LANCZOS4)
    if lab:
        p=Image.fromarray(im[...,::-1]);d=ImageDraw.Draw(p);f=INT(17*q,600);tw=f.getlength(lab);x1,y1=w-9*q,h-9*q;d.rounded_rectangle((x1-tw-12*q,y1-25*q,x1,y1),5*q,fill=(12,12,12));d.text((x1-6*q-tw/2,y1-12.5*q),lab,font=f,fill=(255,255,255),anchor='mm');im=np.asarray(p)[...,::-1].copy()
    if edge:
        p=Image.fromarray(im[...,::-1]).convert('RGB');o=p.copy();ImageDraw.Draw(o).rounded_rectangle((0,0,w-1,h-1),rad*q,outline=(255,255,255),width=max(2,int(1.1*q)));im=np.asarray(Image.blend(p,o,edge))[...,::-1].copy()
    m=Image.new('L',(w*2,h*2));ImageDraw.Draw(m).rounded_rectangle((0,0,w*2-1,h*2-1),rad*q*2,fill=255);m=np.asarray(m.resize((w,h),Image.BOX));return np.dstack([im,m])
_v=cv2.imread('gaz/m2.jpg');VID1=spic(_v[222:481,0:460],412,14);VID2=spic(_v,412,14,'35:49')
COV=[spic(cv2.imread(f'gaz/c{n}-01.png'),172,9,None,.38) for n in range(1,6)]
PG=[spic(cv2.imread(f'gaz/p2-{n:02d}.png'),540,16,None,.25 if n==1 else 0) for n in(1,3,4,12,14,20)]+[spic(cv2.imread(f'gaz/c{n}-01.png'),540,16,None,.25) for n in(1,3,4,5)]
FT=[E5-2+q*(E6-1-E5+2)/6. for q in range(6)];FT=[round(x) for x in FT[:5]]+[E6-1+q*9 for q in range(4)]      # кадры, когда страница уходит: 5 страниц конспекта, потом ещё четыре обложки
def lay(fr,im,cx,cy,sc=1.,ang=0.,al=1.,sh=.5):
    z=sc/1.5
    while z<.5:im=cv2.resize(im,(im.shape[1]//2,im.shape[0]//2),interpolation=cv2.INTER_AREA);z*=2      # сильное уменьшение без ряби
    h,w=im.shape[:2];M=cv2.getRotationMatrix2D((w/2,h/2),ang,z);M[:,2]+=np.array((cx*S-w/2,cy*S-h/2));R_=(np.hypot(w,h)*z/2 if abs(ang)>.01 else max(w,h)*z/2)+40
    x0,x1,y0,y1=[int(v) for v in(max(0,cx*S-R_),min(W,cx*S+R_),max(0,cy*S-R_),min(H,cy*S+R_))]
    if x1-x0<2 or y1-y0<2:return
    M[:,2]-=(x0,y0);o=im.astype(np.float32);a=o[...,3:]/255;o=np.dstack([o[...,:3]*a,a]);o=cv2.warpAffine(o,M,(x1-x0,y1-y0),flags=cv2.INTER_AREA if z<.5 else cv2.INTER_LINEAR);A=o[...,3:]*al
    s=cv2.GaussianBlur(o[...,3],(0,0),14);s=np.roll(s,10,0)[...,None]*sh*al;r=fr[y0:y1,x0:x1].astype(np.float32)*(1-s);fr[y0:y1,x0:x1]=(r*(1-A)+o[...,:3]*al+.5).clip(0,255).astype(np.uint8)
def bk(t,o=1.35):
    t=np.clip(t,0,1);return 1+(o+1)*(t-1)**3+o*(t-1)**2
eo=lambda t:1-(1-np.clip(t,0,1))**3;ei=lambda t:np.clip(t,0,1)**2
ARR=None
FX=[-203,-101.5,0,101.5,203]
def fan(fr,k,u,pulse=0.):
    """пять обложек веером, каждая следующая поверх прошлой: начало каждого названия видно. u — раскрытие 0…1"""
    for p in range(5):
        v=u if p<4 else 1.;lay(fr,COV[p],FX[4]+(FX[p]-FX[4])*v+360,194+abs(p-2)**2*3*v,.8*(1+pulse),-(p-2)*3*v)
def full(k):return E4<=k<E7
def show(fr,k):
    CY_=196
    if E1<=k<E3+9:
        s=(.86+.14*bk((k-E1)/8)) if k<E1+10 else 1.;im=VID1 if k<E2 else VID2;al=min(1,(k-E1+1)/3)
        if k<E3:lay(fr,im,360,CY_,s*(1+.00025*(k-(E1 if k<E2 else E2))),0,al)
        else:u=eo((k-E3+1)/9);lay(fr,VID2,360-109*u,CY_,1.0105*(1-u)+345/412*u)
    elif E3+9<=k<E4:lay(fr,VID2,251,CY_,345/412)
    if E3+5<k<E4:
        u=bk((k-E3-5)/9,1.1);lay(fr,COV[1],576+(1-u)*190,CY_,129/172,-4*(1-u));v=np.clip((k-E3-9)/6,0,1)
        if v>0:arrow(fr,468,CY_,v)
    if full(k):
        d=k-E4;xo=np.clip((k-(E7-8))/8,0,1);xo=xo*xo*(3-2*xo);v=eo((d+1)/7)*(1-xo);b=cv2.GaussianBlur(cv2.resize(fr,(W//4,H//4),interpolation=cv2.INTER_AREA),(0,0),7);b=cv2.resize(b,(W,H),interpolation=cv2.INTER_LINEAR).astype(np.float32)*.42;fr[:]=(fr*(1-v)+b*v+.5).astype(np.uint8)
        if d<9:u=bk((d+1)/9,.8);lay(fr,PG[0],360+(1-u)*200,505-(1-u)*300,.32+.68*u,-5*(1-u))
        elif k<E7-8:
            j=sum(k>=x for x in FT)
            u=eo((k-FT[j-1]+1)/5.) if j else 1.
            lay(fr,PG[j],360,505,.95+.05*u)
            if u<.995:lay(fr,PG[j-1],360-u*700,505+u*26,1,7*u)
        else:lay(fr,PG[-1],360+FX[4]*xo,505-(505-206)*xo,1-(1-.8*172/540)*xo,-6*xo)
    if k>=E7:
        u=bk((k-E7+1)/10,.8);p=(k-E8)/12;fan(fr,k,u,.05*np.sin(np.pi*p) if 0<=p<=1 else 0)
def arrow(fr,x,y,v):
    q=3;w,h=int(64*S),int(40*S);m=Image.new('L',(w*q,h*q));d=ImageDraw.Draw(m);a=S*q;x1=(8+44*v)*a;cy=20*a;lw=int(4.6*a);d.line((8*a,cy,x1,cy),fill=255,width=lw);d.line((x1-11*a,cy-11*a,x1,cy,x1-11*a,cy+11*a),fill=255,width=lw,joint='curve')
    for px,py in((8*a,cy),(x1-11*a,cy-11*a),(x1-11*a,cy+11*a),(x1,cy)):d.ellipse((px-lw/2,py-lw/2,px+lw/2,py+lw/2),fill=255)
    A=np.asarray(m.resize((w,h),Image.BOX)).astype(np.float32)/255;X=int(x*S-w/2);Y=int(y*S-h/2);r=fr[Y:Y+h,X:X+w].astype(np.float32);s=np.clip(cv2.GaussianBlur(A,(0,0),4),0,1)[...,None]*.4;A=A[...,None];fr[Y:Y+h,X:X+w]=(r*(1-s)*(1-A)+255*A+.5).clip(0,255).astype(np.uint8)
print('концовка',[round(e/30,2) for e in(E1,E2,E3,E4,E5,E6,E7,E8)])
# ---------- камера ----------
PT=130;JB=[k for k in range(1,N) if FR[k]-FR[k-1]!=1];ED=[0]+JB+[N]
# ритм крупностей автора: 1, 3, 5, «обязательно», 8, 10, 11 и «сохрани» крупнее, остальные мельче (у него в 1,17–1,33 раза; у нас сколько помещается между списком и обложкой)
ZT_=[1.02,1.02,1.0,1.16,1.0,1.0,1.12,1.0,1.05,1.11,1.11,1.0,1.14,1.0,1.16,1.0,1.16,1.0,1.18,1.0,1.07,1.0,1.0,1.14,1.0,1.07];assert len(ZT_)==len(ED)-1,len(ED)
def path():
    F=FC[FR];x,y,lip,hl,hr,ht=(F[:,q].copy() for q in(1,2,3,6,7,8));seg=list(zip(ED,ED[1:]));Z=np.ones(N);CP=np.zeros(N)
    def lp(z,sg):
        w=np.exp(-.5*(np.arange(-3*sg,3*sg+1)/sg)**2);w/=w.sum();return np.convolve(np.pad(z,3*sg,'edge'),w,'valid')
    ht=np.array([np.median(ht[max(0,i-3):i+4]) for i in range(N)]);hs=np.concatenate([lp(ht[p:q],12) for p,q in seg])
    for (p,q),zt in zip(seg,ZT_):
        late=p>=SAVE-1;bot=(SY-14-22) if late else CY0-13;m=float((lip[p:q]-hs[p:q]).max());cap=(326 if zt>1.1 else 342 if zt>1.02 else 350) if late else (356 if p==0 else 345 if zt>1.02 else 362);z=min(zt,(bot-cap)/m)
        if z<1:cap=max(338,bot-m);z=1.
        Z[p:q]=z;CP[p:q]=cap
    X=np.concatenate([lp(x[p:q],20) for p,q in seg])+14/Z;T=hs-CP/Z;lx=360-360/Z
    def fix(C,F_,lo,hi):
        C=np.clip(C,lo,hi)
        for it in range(6):
            for (p,q),(p2,q2) in zip(seg,seg[1:]):
                if abs(Z[p2]-Z[q-1])>.012:continue
                d=(F_[p2]-C[p2])-(F_[q-1]-C[q-1]);n1=min(q-p,30);n2=min(q2-p2,30);C[q-n1:q]-=d/2*(.5-.5*np.cos(np.pi*np.linspace(0,1,n1)));C[p2:p2+n2]+=d/2*(.5+.5*np.cos(np.pi*np.linspace(0,1,n2)))
            C=np.clip(C,lo,hi)
            if it in(2,4,5):
                for p,q in seg:n=q-p;e=np.clip(np.minimum(np.arange(n),n-1-np.arange(n))/10,0,1);C[p:q]=C[p:q]*(1-e)+lp(C[p:q],5)*e
        return np.clip(C,lo,hi)
    cx=fix(X,x,360-lx,360+lx);top=fix(T,y,-PT+2,1280-1280/Z);L=(lip-top)*Z;hy=(ht-top)*Z;o=(x-cx)*Z+360
    for q,(p,e) in enumerate(seg):print(f'{p/30:.2f} Z {Z[p]:.3f} кепка {hy[p:e].min():.0f} губа {L[p:e].max():.0f} лицо x {720-np.median(o[p:e]):.0f}',end=' | ')
    print('\nпрыжок при одной крупности:',[(round(p2/30,2),round(((x[p2]-cx[p2])-(x[q-1]-cx[q-1]))*Z[p2]*S),round(((y[p2]-top[p2])-(y[q-1]-top[q-1]))*Z[p2]*S)) for (p,q),(p2,q2) in zip(seg,seg[1:]) if abs(Z[p2]-Z[q-1])<=.012]);return cx,top,Z
CX,TOP,ZA=path()
yy=np.arange(H)/S;u=np.clip((yy-300)/300,0,1);SCR=(float(os.environ.get('SCR',.6))+(1-float(os.environ.get('SCR',.6)))*(u*u*(3-2*u))).astype(np.float32)[:,None,None]
WL=np.load('wall.npy')[FR];TG=np.array((188.,206.,213.))      # стена одного тона во всём ролике: одна цветокоррекция на весь кадр
GN=np.concatenate([np.stack([np.convolve(np.pad(TG[c]/WL[p:q,c],12,'edge'),np.ones(25)/25,'valid') for c in range(3)],1) for p,q in zip(ED,ED[1:])]).astype(np.float32);print('поправка цвета',GN.min(0).round(2),GN.max(0).round(2))
rng=np.random.default_rng(1);DIT=rng.uniform(-.7,.7,(H,W,1)).astype(np.float32)
EXP=float(os.environ.get('EXP',0))
def tone(x):return x if not EXP else 255*(x.clip(0,255)/255)**(1+EXP)*(1-.1*EXP)      # одна мягкая кривая на весь кадр
def draw(f,k):
    f=cv2.flip(f,1);q=f.shape[1]/720;pt=int(PT*q)                     # съёмка зеркальная: надпись на кепке разворачиваем
    f=cv2.copyMakeBorder(f,pt,0,0,0,cv2.BORDER_REFLECT_101);z=S*ZA[k]/q;fr=cv2.warpAffine(f,np.float32([[z,0,W/2-z*(720-CX[k])*q],[0,z,-z*(TOP[k]*q+pt)]]),(W,H),flags=cv2.INTER_AREA if z<.7 else cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
    fr=(tone(fr.astype(np.float32)*GN[k])*SCR+DIT+.5).clip(0,255).astype(np.uint8)
    if k<SAVE:
        al=[0,.3,.6,.85,1][min(k,4)]
        put(fr,BASE,WHT,al=al);cur=max([q for q in range(12) if k>=IS[q]],default=-1)
        for q in range(cur+1):
            nx=IS[q+1] if q<11 else 10**9;d=k-IS[q];a=(al if q==0 else [0,.05,.15,.55,.75,1][min(d,5)]);w=np.clip((k-(nx-5))/3,0,1);put(fr,ITM[q],ORG*(1-w)+WHT*w,al=a)
        n=[n for c,n in CS if k>=c][-1];a,m=CC[n];x,y=int(round(CX0*S)),int(round(CY0*S));h,w=a.shape[:2];r=fr[y:y+h,x:x+w].astype(np.float32);fr[y:y+h,x:x+w]=(r*(1-m)+a*m+.5).astype(np.uint8)
    else:
        if k<CTA+6:bookmark(fr,k-SAVE,min(1,(CTA+6-k)/6))
        show(fr,k)
        for a,b,t in SUB:
            if a<=k<b:
                A,o=LS[t];y=int((SY-40+(112 if full(k) else 0))*S);put(fr,A,WHT,.75,y)
                if o is not None:put(fr,o,ORG,.75,y)
    return fr
if sys.argv[1]=='--still':
    c=cv2.VideoCapture(SRC)
    for t in map(float,sys.argv[2].split(',')):k=min(N-1,f30(t));c.set(1,int(FR[k]));cv2.imwrite(f'rf/st_{t}.png',draw(c.read()[1],k))
    sys.exit()
# ---------- звук ----------
rd=lambda p,*x:np.frombuffer(sp.run(['ffmpeg','-v','error',*x,'-i',p,'-ac','2','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout,np.float32).reshape(-1,2).copy()
a=rd(SRC);P=[]
for x,y in K:p=a[x*1600:y*1600].copy();r=np.linspace(0,1,288)[:,None];p[:288]*=r;p[-288:]*=r[::-1];P.append(p)
v=np.concatenate(P);v=np.pad(v,((0,max(0,N*1600-len(v))),(0,0)))[:N*1600];sp.run(['ffmpeg','-v','error','-y','-f','f32le','-ac','2','-ar',str(SR),'-i','-','-c:a','pcm_f32le','voice.wav'],input=v.tobytes(),check=True)
print(sp.run(['python3','/home/claude/reels-temp/tools/mix_fon.py','voice.wav','aud0.wav'],capture_output=True,text=True).stdout.strip());m=rd('aud0.wav');tp=rd('tap.wav');vr=np.sqrt((v[np.abs(v).max(1)>.02]**2).mean());tp*=vr*.57/np.sqrt((tp[:4800]**2).mean());i0=(SAVE+18)*1600;m[i0:i0+len(tp)]+=tp[:len(m)-i0]
SC=dict(soft=(.08,.75),paper=(.05,.4),swish=(0,1),pop=(0,1))
def fx(n,k,db,cut=(0,9)):
    a=rd(f'sfx/{n}.mp3')[int(cut[0]*SR):int(cut[1]*SR)];a=a*(vr*10**(db/20)/max(1e-4,max(np.sqrt((a[i:i+2400]**2).mean()) for i in range(0,max(1,len(a)-2400),1200))));e=np.linspace(1,0,min(960,len(a)))[:,None];a[-len(e):]*=e;i=max(0,int(k*1600));a=a[:len(m)-i];m[i:i+len(a)]+=a
FXL=[('soft',E1-3,-13),('swish',E3+4,-13),('soft',E4-3,-11)]+[('paper',x,-12) for x in FT]+[('swish',E7-5,-13),('pop',E8+3,-15)]
for n_,k_,d_ in FXL:fx(n_,k_,d_,SC[n_])
sp.run(['ffmpeg','-v','error','-y','-f','f32le','-ac','2','-ar',str(SR),'-i','-','-c:a','pcm_f32le','aud1.wav'],input=m.astype(np.float32).tobytes(),check=True)
sp.run('ffmpeg -v error -y -i aud1.wav -af alimiter=limit=0.82:level=disabled:attack=2:release=40 -c:a pcm_f32le aud.wav'.split(),check=True)
if sys.argv[1]=='--audio':sys.exit()
def part(j,k0,k1):
    c=cv2.VideoCapture(SRC);c.set(1,int(FR[k0]));cur=int(FR[k0])-1;f=None
    enc=sp.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r','30','-i','-','-c:v','libx264','-threads','1','-crf','15','-preset','medium','-vf','scale=out_color_matrix=bt709','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-pix_fmt','yuv420p',f'_p{j}.mp4'],stdin=sp.PIPE)
    for k in range(k0,k1):
        if FR[k]-cur>40:c.set(1,int(FR[k]));cur=int(FR[k])-1
        while cur<FR[k]:
            ok,z=c.read()
            if not ok:break
            f=z;cur+=1
        enc.stdin.write(draw(f,k).tobytes())
    enc.stdin.close();enc.wait()
import multiprocessing as mp
cv2.setNumThreads(1);E=[N*q//4 for q in range(5)];pr=[mp.get_context('fork').Process(target=part,args=(q,E[q],E[q+1])) for q in range(4)];[p.start() for p in pr];[p.join() for p in pr];assert all(p.exitcode==0 for p in pr)
open('_l.txt','w').write(''.join(f"file '_p{q}.mp4'\n" for q in range(4)))
sp.run(['ffmpeg','-v','error','-y','-f','concat','-i','_l.txt','-i','aud.wav','-map','0:v','-map','1:a','-c:v','copy','-c:a','aac','-b:a','256k','-tag:v','avc1','-movflags','+faststart',sys.argv[1]],check=True);print('кадров',N)
