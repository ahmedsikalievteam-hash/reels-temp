import json,subprocess as sp,numpy as np,cv2,sys,os,re
from PIL import Image,ImageDraw,ImageFont
W,H,SR,S,Q=1080,1920,48000,1.5,3
f30=lambda t:int(round(t*30));SRC='src.mp4';START,END=12/30,120.5
HOOK=[*range(0,75),*range(434,474)]      # кадры оригинала в полноэкранной вставке, как у автора (115 кадров)
# (конец голоса, начало голоса, оставить паузы)
SIL=[(2.94,8.60,.12),(11.655,11.93,.13),(13.73,14.05,.14),(17.12,17.47,.13),(19.60,22.10,.15),(23.86,24.095,.13),(25.85,29.89,.16),(35.05,37.30,.15),(39.60,39.91,.14),(42.32,43.24,.14),(45.25,52.62,.15),(56.03,56.38,.14),(59.58,71.00,.15),(72.775,73.0,.12),(76.06,87.49,.15),(91.35,92.85,.15),(94.135,94.38,.13),(96.60,99.28,.15),(106.54,112.05,.15),(114.06,114.38,.14),(117.46,117.71,.13)]
if os.path.exists('small.npy'):G=np.load('small.npy')
else:
    c=cv2.VideoCapture(SRC);G=[]
    while 1:
        ok,f=c.read()
        if not ok:break
        G.append(cv2.GaussianBlur(cv2.resize(f,(90,160),interpolation=3),(0,0),1))
    G=np.array(G);np.save('small.npy',G)
FC=np.concatenate([np.load(f'_f{p}.npy') for p in(0,1)])   # k, нос x/y, губа y, кончик x/y, волосы лев/прав/верх
IN=[233,1509,1951,1982,2104,2349,2444,2765]                # склейки внутри исходника
def best(a,b,k):
    n=int((b-a-k)*30+.5);lo=int(np.ceil((a+.045)*30-1e-6));hi=int((b-.045)*30+1e-6)-n
    while hi<lo:n-=1;hi+=1
    return min((float(np.hypot(*(FC[i+n,1:3]-FC[i-1,1:3])))+.5*abs(G[i-1].astype(float)-G[i+n]).mean(),i,n) for i in range(lo,hi+1))
cuts=[]
for a,b,k in SIL:d,i,n=best(a,b,k);cuts.append((i/30,n,i,round(d,1)))
FR=[];AS=[];c=START;ci=f30(START);NH=len(HOOK)
for q,(a,n,i,d) in enumerate(cuts):
    AS.append((c,a));FR+=range(ci,i);c=a+n/30;ci=i+n
    if q==0:H0=len(FR);FR+=[-1]*NH
e=f30(END);FR+=range(ci,e);N=len(FR);TOT=N/30;AS.append((c,e/30));FR=np.array(FR);H1=H0+NH
def tm(t):
    o=0
    for q,(a,b) in enumerate(AS):
        if t<a:return o
        if t<=b:return o+t-a
        o+=b-a+(NH/30 if q==0 else 0)
    return o
json.dump(dict(cuts=AS,hook=[H0/30,H1/30],total=TOT),open('cuts.json','w'));print('итог',round(TOT,2),'вставка',H0/30,H1/30,'паузы',[round((i/30-a)+(b-(i+n)/30),2) for (a,b,_),(_,n,i,_) in zip(SIL,cuts)],'скачки',[x[3] for x in cuts])
if sys.argv[1]=='--cuts':sys.exit()
# ---------- титры ----------
TX='''Этот ролик доказывает, что | недосказанность | продаёт | Этот блогер мог бы | просто сказать: | #собираю папе обед | и набрал бы | пару тысяч просмотров, | а вместо этого | он набрал почти | 15{пятнадцать} миллионов, | потому что добавил | два приёма | из психологии. | Первый заставляет нас | смотреть, | а второй заставляет нас | подписаться. | Первое: | вот эта оценка | заставляет нас ждать, | что папа сейчас | поставит обеду балл. | И у нас в голове | открывается | разрыв любопытства: | теперь нам надо узнать, | сколько же он поставит. | И мы досмотрим | до конца, | чтобы это узнать. | Второе: | одно слово | заставляет нас | захотеть подписаться. | Большинство держало бы | интригу только | на этом одном обеде. | А этот блогер | зацепил нас так, | что мы хотим теперь | смотреть каждый | его следующий ролик. | И всё это | вот этим одним словом. | Ты его уже заметил? | Это слово | «пока». | «Собираю папе обед, | пока он не поставит | 10{десять} из 10{десяти}». | Оно открывает | ещё один разрыв | любопытства, | и теперь нам надо | подписаться, | чтобы узнать, | какой же обед | получит 10{десять} из 10{десяти}. | Как использовать это | в своём блоге? | Напиши слово «БЛОГ» | в комментариях. | Я скину бесплатную | диагностику. | Она буквально | за минуту покажет, | где именно ты застрял.'''
WD=[w for w in json.load(open('g_raw.json')) if any(a-.12<=w['s'] and w['e']<=b+.25 for a,b in AS)]
nz=lambda x:x.lower().strip(',.?!«»:—#').replace('ё','е');env=np.load('env5.npy')
def on(t):
    k=int(t*200)
    if env[max(0,k-12):k+1].max()>-44 and env[k:k+8].min()>-50:return t
    for q in range(max(0,k-10),k+60):
        if env[q]>-44:return q/200
    return t
CH=[];i=0;WS={}
for ch in TX.split('|'):
    ch=ch.strip();i0=i
    for t in ch.split():
        m=re.search(r'\{(.+?)\}',t);p=m[1] if m else nz(t);w=WD[i]['w'].replace('ё','е')
        assert p==w or (p,w)==('оно','он'),(ch,p,WD[i-2:i+3]);i+=1
    CH.append([on(WD[i0]['s']),WD[i-1]['e'],re.sub(r'\{.+?\}','',ch)])
assert i==len(WD),WD[i:]
AA=[round(tm(c[0])*30)/30 for c in CH];AA[0]=0
def at(sub,n=0):
    """время начала n-го титра, который начинается с sub"""
    return [a for a,c in zip(AA,CH) if c[2].startswith(sub)][n]
def atw(word,after):                      # слово внутри титра, после титра after
    t0=at(after)
    return next(round(tm(on(w['s']))*30)/30 for w in WD if tm(w['s'])>=t0-.15 and w['w'].startswith(word))
SUB=[]
for q,(a,c) in enumerate(zip(AA,CH)):
    b=AA[q+1] if q+1<len(CH) else TOT+1
    if a<H0/30:b=min(b,H0/30)
    SUB.append((a,b,c[2]))
json.dump([dict(t=round(a,3),text=t.lstrip('#')) for a,b,t in SUB],open('subs.json','w'),ensure_ascii=False)
print('титры короче 0,3 с:',[(t,round(b-a,2)) for a,b,t in SUB if b-a<.3])
# ---------- шрифты ----------
KF='/home/claude/reels-temp/kit/fonts/';FF={}
def fnt(n,z,ax=None):
    n0=n;n=(n,str(ax))
    if (n,z) not in FF:
        f=ImageFont.truetype(KF+n0,z)
        if ax:f.set_variation_by_axes(ax)
        FF[n,z]=f
    return FF[n,z]
TT=lambda z:fnt('tiktok-var.ttf',int(round(z*S*Q))+0,[16,100,750,0]);TB=lambda z:fnt('tiktok700.ttf',int(round(z*S*Q)));CN=lambda z:fnt('tiktok-var.ttf',int(round(z*S*Q)),[24,75,620,0]);VK=lambda z:fnt('vollkorn900.ttf',int(round(z*S*Q)))
def size(fn,t,w):
    z=8
    while fn(z+.25).getlength(t)/S/Q<w:z+=.25
    return z
Zsub=38.0;Zcap=size(CN,"packing my dad's lunch until",603);Zlab=size(CN,'1 –> watch',240);Zpill=size(TB,'14.8M views',232);Zq=size(TT,"“packing my dad's lunch”",394)
Zcap=min(Zcap,size(CN,'собираю папе обед, пока',562))
print('кегли',dict(sub=Zsub,cap=Zcap,lab=Zlab,pill=Zpill,q=Zq),'титр макс',round(max(TT(Zsub).getlength(t.lstrip('#'))/S/Q for _,_,t in SUB)))
def text(lines,ol,sh=.5,w=720,h=1280,sc=1.0):
    """lines: (текст, центр x, центр строчных y, шрифт); слой RGBA (float) в масштабе sc*S, сглаживание через Q"""
    a=Image.new('L',(int(w*S*Q),int(h*S*Q)));d=ImageDraw.Draw(a)
    for t,cx,cy,f in lines:
        m=f.getmask('н').getbbox();hh=m[3]-m[1];b=f.getbbox(t,anchor='ls');d.text((cx*S*Q-(b[0]+b[2])/2,cy*S*Q+hh/2),t,font=f,fill=255,anchor='ls')
    A=np.asarray(a.resize((int(round(w*S*sc)),int(round(h*S*sc))),Image.BOX if sc==1 else Image.LANCZOS)).astype(np.float32)/255;r=ol*S*sc
    D=np.asarray(a);y,x=np.where(D>0)[0],0;y0,y1=max(0,int(y.min()-ol*S*Q*3)),int(y.max()+ol*S*Q*3)+1;n=int(ol*S*Q)*2+1
    O=np.zeros_like(D);O[y0:y1]=cv2.dilate(D[y0:y1],cv2.getStructuringElement(2,(n,n)));O=cv2.resize(O,(A.shape[1],A.shape[0]),interpolation=cv2.INTER_AREA).astype(np.float32)/255
    shd=cv2.GaussianBlur(O,(0,0),max(.6,5*S*sc))*sh;al=np.maximum(O,shd);al=A+al*(1-A);return A,al
def lay(fr,L,col=(255,255,255),y0=0):
    A,al=L;ys=np.where(al.max(1)>.004)[0]
    if not len(ys):return
    a,b=ys[0],ys[-1]+1;r=fr[a:b].astype(np.float32);A,al=A[a:b,:,None],al[a:b,:,None];fr[a:b]=(r*(1-al)+np.array(col,np.float32)*A+.5).clip(0,255).astype(np.uint8)
SY=float(os.environ.get('SY',734));DY=SY-682      # строка титров; у автора 682, вставки сдвигаются вместе с ней
LS={t:text([(t,360,SY,TT(Zsub if 'БЛОГ' not in t else Zsub*1.18))],2.6) for _,_,t in SUB if t[0]!='#'}
LG={t:text([(t,360,SY+22,TT(Zsub))],2.6) for t in('А этот блогер','зацепил нас так,','что мы хотим теперь','смотреть каждый','его следующий ролик.')}
Zb=size(VK,'НЕДОСКАЗАННОСТЬ',556);Zb2=Zb*1.32
B1=text([('НЕДОСКАЗАННОСТЬ',360,SY+22,VK(Zb))],3.2);B2=text([('НЕДОСКАЗАННОСТЬ',360,SY+22,VK(Zb)),('ПРОДАЁТ',360,SY+94,VK(Zb2))],3.2)
CAPT=[('День 41',360,192),('собираю папе обед, пока',360,261),('он не поставит 10/10',360,331)]
CAP=text([(t,x,y,CN(Zcap)) for t,x,y in CAPT],2.4,.35)
def rich(txt,f1,f2):pass
L1=text([('1 –> смотреть',360,792+DY,CN(Zlab))],3.0);L2=text([('1 –> смотреть',360,792+DY,CN(Zlab)),('2 –> подписаться',360,878+DY,CN(Zlab))],3.0)
def rgba(w,h,fn):
    im=Image.new('RGBA',(int(w*S*Q),int(h*S*Q)),(0,0,0,0));fn(ImageDraw.Draw(im),S*Q);return np.asarray(im.resize((int(round(w*S)),int(round(h*S))),Image.LANCZOS)).astype(np.float32)[...,[2,1,0,3]]
def put(fr,im,x,y):
    x,y=int(round(x*S)),int(round(y*S));h,w=im.shape[:2];h=min(h,H-y);im=im[:h]
    if im.shape[2]==3:fr[y:y+h,x:x+w]=im;return
    a=im[...,3:]/255;r=fr[y:y+h,x:x+w].astype(np.float32);fr[y:y+h,x:x+w]=(r*(1-a)+im[...,:3]*a+.5).astype(np.uint8)
def pill():
    t='14,8 млн просмотров';f=TB(Zpill);b=f.getbbox(t,anchor='ls');w=(b[2]-b[0])/S/Q+28;h=83
    m=f.getmask('н').getbbox();hh=m[3]-m[1]
    def d(D,k):D.rounded_rectangle((0,0,w*k-1,h*k-1),14*k,fill=(255,255,255,255));D.text((w*k/2-(b[0]+b[2])/2,h*k/2+hh/2),t,font=f,fill=(0,0,0,255),anchor='ls')
    return rgba(w,h,d),w
PILL,PW=pill()
def card(w):                              # карточка профиля: без ника, на русском
    k0=w/373;h=144*k0
    def d(D,k):
        k*=k0;D.rectangle((0,0,373*k,144*k),fill=(11,14,20,255));D.line(((30*k,16*k),(23*k,24*k),(30*k,32*k)),fill=(255,255,255,255),width=int(2.4*k))
        for q in range(3):D.ellipse((337*k+q*7*k,22.5*k,340.5*k+q*7*k,26*k),fill=(255,255,255,255))
        D.text((56*k,24*k),'Профиль',font=TB(15*k0),fill=(255,255,255,255),anchor='lm')
        D.ellipse((14*k,54*k,94*k,134*k),fill=(214,216,220,255));D.ellipse((41*k,69*k,67*k,95*k),fill=(255,255,255,255));D.pieslice((29*k,99*k,79*k,149*k),180,360,fill=(255,255,255,255))
        for x,n,t in((148,'42','публикации'),(238,'438 тыс.','подписчики'),(325,'0','подписки')):D.text((x*k,82*k),n,font=TB(17*k0),fill=(255,255,255,255),anchor='mm');D.text((x*k,104*k),t,font=TT(12.5*k0),fill=(235,235,238,255),anchor='mm')
    return rgba(w,h,d)
CARD1,CARD2=card(373),card(440)
VL=text([('14,8 млн',360,200,TT(17))],1.2)
# ---------- вставки: чистые кадры оригинала + русский текст ----------
_c={}
def base(k,cap=True):
    if k not in _c:
        if len(_c)>40:_c.clear()
        f=cv2.imread(f'clean/{k}.png');assert f is not None,k
        if cap:lay(f,CAP)
        _c[k]=f
    return _c[k]
def ins(f,w,h,off=0):
    """кадр, ужатый до ширины w, вырезка высотой h со сдвигом off (доля высоты)"""
    ww=int(round(w*S));z=cv2.resize(f,(ww,int(round(ww*16/9))),interpolation=cv2.INTER_AREA);o=max(0,int(round(off*z.shape[0])));return z[o:o+int(round(h*S))].copy()
def red(fr,pts,w,p=1.0,col=(38,22,214)):
    n=max(2,int(len(pts)*p));cv2.polylines(fr,[np.round(np.array(pts[:n])*S*16).astype(np.int32)],False,col,int(round(w*S)),cv2.LINE_AA,4)
QCAP=text([('«собираю папе обед»',360,0,TT(Zq))],2.6)if 0 else None
GR=[cv2.imread(f'rf/grid{q}.png') for q in(1,2,3)]
EV=[]
def ev(a,b,fn):EV.append((a,b,fn))
T=H0/30
def hook_ins(fr,t):
    put(fr,ins(base(302),238,424),241,716+DY);put(fr,PILL,360-PW/2,1062+DY)
ev(0,T,hook_ins)
qa,qb=at('#собираю'),at('а вместо')
QT=None
def lunch(fr,t):
    z=ins(cv2.imread('clean/179.png') if 'l' not in _c else _c['l'],413,480,.317);put(fr,z,153.5,716+DY);lay(fr,QL)
QL=text([('«собираю папе обед»',360,764+DY,TT(Zq))],2.6);ev(qa,qb,lunch)
def m15(fr,t):put(fr,ins(base(302),234,416),243,731+DY);lay(fr,V15)
def tri(L,x,y,s):
    A,al=L;m=Image.new('L',(W*Q,H*Q));ImageDraw.Draw(m).line([(x*S*Q,y*S*Q),((x+s)*S*Q,(y+s*.58)*S*Q),(x*S*Q,(y+s*1.16)*S*Q),(x*S*Q,y*S*Q),((x+s)*S*Q,(y+s*.58)*S*Q)],fill=255,width=int(1.6*S*Q),joint='curve');m=np.asarray(m.resize((W,H),Image.BOX)).astype(np.float32)/255;return np.maximum(A,m),np.maximum(al,np.maximum(m,cv2.GaussianBlur(m,(0,0),3)*.6))
V15=text([('14,8 млн',330,1122+DY,TT(18))],1.0,.6);V15=tri(V15,264,1113+DY,14)
ev(at('15 миллионов'),at('Первый заставляет'),m15)
ev(at('Первый заставляет')+4/30,at('а второй'),lambda fr,t:lay(fr,L1))
ev(at('а второй'),at('Первое:'),lambda fr,t:(lay(fr,L2),put(fr,CARD1,173.5,925+DY)))
r0=atw('оценка','вот эта')
UL=[(226+x,969+DY-7*x/286-3*np.sin(np.pi*x/286)+1.2*np.sin(x/23)) for x in range(0,287,4)]
def rate(fr,t):put(fr,ins(base(302),405,329),157.5,738+DY);red(fr,UL,5.2,min(1,(t-r0-.35)/.25),(14,34,212)) if t>r0+.35 else None
ev(r0,at('И у нас'),rate)
g0,g1=at('открывается'),at('Второе:')
def gap(fr,t):put(fr,ins(base(min(302,119+f30(t-g0))),260,461),230,719+DY)
ev(g0,g1,gap)
c0,c1,c2,c3,c4=at('зацепил'),at('смотреть каждый'),atw('каждый','смотреть каждый'),atw('следующий','смотреть каждый'),at('вот этим')
ev(c0,c1,lambda fr,t:put(fr,CARD2,140,767+DY+22))
GP=[(98,733+DY),(261,780+DY),(406,729+DY)]
for q,a in enumerate((c1,c2,c3)):ev(a,c4,lambda fr,t,q=q:put(fr,GR[q],GP[q][0],GP[q][1]+22))
ev(c4,at('Это слово'),lambda fr,t:put(fr,ins(base(179),292,462,.077),214,734+DY))
w0=at('Это слово');pk=at('«пока»')
def poka(fr,t):
    put(fr,ins(base(179),508,244,.082),106,778+DY)
    if t>=pk:red(fr,EL,3.2,min(1,(t-pk+1/30)/.2))
f=CN(Zcap*508/720);tw=f.getlength('собираю папе обед, пока')/S/Q;pw=f.getlength('пока')/S/Q;ex=360+tw/2-pw/2;ey=778+DY+(261/1280-.082)*508*16/9
EL=[(ex+(pw/2+17)*(1+.0016*q)*np.cos(-2.25+q/75*2*np.pi*1.25),ey+(24+.11*q)*np.sin(-2.25+q/75*2*np.pi*1.25)) for q in range(76)]
ev(w0,at('и теперь'),poka)
j0=at('и теперь');ev(j0,at('Как использовать'),lambda fr,t:put(fr,ins(base(min(1142,1118+f30(t-j0)),False),260,461),230,719+DY))
# ---------- виртуальная камера ----------
JB=[k for k in range(1,N) if FR[k]-FR[k-1]!=1];ED=[0]+JB+[N];ED=sorted(set(ED));FI=np.where(FR<0,FR[H0-1],FR);SC=set(IN)
sn=lambda t:max([j for j in ED if j<=f30(t)+1 and f30(t)-j<=9] or [f30(t)])      # смена крупности ровно на склейке
PZ=np.ones(N)
for a,b in((at('Первый заставляет'),at('Первое:')),):PZ[sn(a):sn(b)]=1.06      # наезды автора
ZB=np.full(N,1.10);ZB[sn(at('Второе:')):sn(at('А этот'))]=1.03;ZB[sn(at('А этот')):sn(at('И всё это'))]=.97     # где он ближе к камере, кадр меньше: лицо одного размера
ZB[sn(at('Большинство')):sn(at('А этот'))]=1.0;ZB[sn(at('И всё это')):sn(at('Как использовать'))]=1.16;PB,PS=175,13      # запас: низ и бока достроены отражением (чёрная кофта, стена)
GA,GB=sn(at('А этот')),sn(at('И всё это'));GD=22            # здесь титр и вставки ниже на GD, а на широко открытом рту кадр плавно мельче
_n=FC[FI][:,3]-FC[FI][:,8];_z=np.clip((734+GD-15-24-16)/_n[GA:GB],.92,.97);_z=np.array([_z[max(0,i-8):i+9].min() for i in range(GB-GA)]);_w=np.exp(-.5*(np.arange(-18,19)/6)**2);_w/=_w.sum();ZB[GA:GB]=np.convolve(np.pad(_z,18,'edge'),_w,'valid');PS=34
def path():
    F=FC[FI];x,y,lip,hl,hr,ht=(F[:,q].copy() for q in(1,2,3,6,7,8));Z=ZB
    seg=[(p,q) for p,q in zip(ED,ED[1:]) if FR[p]>=0]
    def lp(z,sg):
        w=np.exp(-.5*(np.arange(-3*sg,3*sg+1)/sg)**2);w/=w.sum();return np.convolve(np.pad(z,3*sg,'edge'),w,'valid')
    def each(z,fn):
        o=np.zeros(N)
        for p,q in seg:o[p:q]=fn(z[p:q])
        return o
    env_=lambda f,r,s:(lambda z:lp(np.array([f(z[max(0,i-r):i+r+1]) for i in range(len(z))]),s))
    X=each(x,lambda z:lp(z,20));hc=each(ht,env_(min,12,8));q_=[s for s in seg if GA<=s[0]<GB]
    for p,q in q_:hc[p:q]=env_(min,3,4)(ht[p:q])         # тут он качается: верх идёт за волосами плотнее, губа не доходит до титра
    cap=np.clip(hc-16/Z,0,1280+np.where(Z>1.12,0,PB)-1280/Z);h=360/Z;lx=np.maximum(0,360-h)
    lx=np.where(Z<1.04,360+PS-h,lx);hi=np.clip(each(hl,env_(min,9,5))-9+h,360-lx,360+lx);lo=np.clip(each(hr,env_(max,9,5))+9-h,360-lx,360+lx);bad=lo>hi;m=(lo+hi)/2;lo=np.where(bad,m,lo);hi=np.where(bad,m,hi)
    pr=[(s1,s2) for s1,s2 in zip(seg,seg[1:]) if s1[1]==s2[0]]
    def fix(C,F_,lo,hi):
        C=np.clip(C,lo,hi)
        for it in range(6):
            for (p,q),(p2,q2) in pr:
                d=(F_[p2]-C[p2])*Z[p2]-(F_[q-1]-C[q-1])*Z[q-1];n1=min(q-p,38);n2=min(q2-p2,38);C[q-n1:q]-=d/2/Z[q-1]*(.5-.5*np.cos(np.pi*np.linspace(0,1,n1)));C[p2:p2+n2]+=d/2/Z[p2]*(.5+.5*np.cos(np.pi*np.linspace(0,1,n2)))
            C=np.clip(C,lo,hi)
            if it in(2,4,5):
                for p,q in seg:n=q-p;e=np.clip(np.minimum(np.arange(n),n-1-np.arange(n))/10,0,1);C[p:q]=C[p:q]*(1-e)+lp(C[p:q],3 if F_ is y and GA<=p<GB else 6)*e
        return np.clip(C,lo,hi)
    CX=fix(np.clip(X,lo,hi),x,lo,hi);top=fix(cap.copy(),y,np.zeros(N),cap)
    v=FR>=0;zz=Z*PZ;ta=top+(ht-top)*(1-1/PZ)*.72;sg_=np.zeros(N);sg_[GA:GB]=GD;L=((lip-ta)*zz-sg_)[v];hy=((ht-ta)*zz)[v];hh=360/zz
    print('прыжок на склейках, px из 1080:',[(round(p2/30,2),round(((x[p2]-CX[p2])*Z[p2]-(x[q-1]-CX[q-1])*Z[q-1])*S),round(((y[p2]-top[p2])*Z[p2]-(y[q-1]-top[q-1])*Z[q-1])*S)) for (p,q),(p2,q2) in pr])
    k=np.where(v)[0];print('низ губы',np.percentile(L,[2,50,98,100]).round(),'губа ближе 18 px к титру, кадров',int((L>SY-15).sum()),[round(q/30,1) for q in k[L>SY-15][::8]],'верх волос',np.percentile(hy,[0,2,50]).round(),'| бока <4 px:',int((((hl-CX+hh)*zz)[v]<4).sum()),int((((CX+hh-hr)*zz)[v]<4).sum()),'| центр',np.percentile(((x-CX)*zz+360)[v],[2,50,98]).round(),'| скорость',round(max(abs(np.diff(CX[p:q])).max() for p,q in seg),1),round(max(abs(np.diff(top[p:q])).max() for p,q in seg),1))
    use=(top+1280/Z-1280).clip(0)      # сколько строк снизу достроено: там не должно быть руки
    c=cv2.VideoCapture(SRC);bad=[]
    for k in range(0,N,3):
        if FR[k]<0 or use[k]<3:continue
        c.set(1,int(FI[k]));a=c.read()[1][1280-int(use[k])-2:];r=a[...,2].astype(int)-a[...,0];bad+=[(round(k/30,1),int(((r>45)&(a[...,2]>110)).sum()))] if ((r>45)&(a[...,2]>110)).sum()>150 else []
    print('рука в достроенной части:',bad);return CX,top,ht
CX,TOPY,HT=path()
OFF=[234,176,122,78,52,34,20,11,5,1];ROT=[7,5.2,3.6,2.4,1.5,.9,.5,.25,.1,0]     # въезд камеры снизу, как у автора
HB=(at('смотреть каждый')-.1,at('И всё это')+.1)          # здесь рука уходит за нижний край: продолжаем её вниз, а не зеркалим
_s=[]
_c0=cv2.VideoCapture(SRC)
for _k in range(GA,GB,5):_c0.set(1,int(FI[_k]));_s.append(_c0.read()[1][-PB-1:])
S0=np.median(_s,0)[::-1][1:].astype(np.float32)           # чистая кофта без руки
def pad(f,k):
    g=cv2.copyMakeBorder(f,0,PB,0,0,cv2.BORDER_REFLECT_101)
    if HB[0]<=k/30<=HB[1]:                                 # рука уходит вниз: продолжаем её и гасим в рукав
        e=g[1280:].astype(np.float32);row=cv2.GaussianBlur(f[1258:1280].mean(0)[None].astype(np.float32),(41,1),9)[0]
        m=((row[:,2]-row[:,0]>22)&(row[:,2]>62)).astype(np.float32)[None];sk=((e[...,2]-e[...,0]>24)&(e[...,2]>55)).max(0)[None].astype(np.float32)
        m=cv2.GaussianBlur(m,(0,0),7)[...,None];sk=cv2.GaussianBlur(cv2.dilate(np.maximum(sk,m[...,0]),np.ones((1,31))),(0,0),9)[...,None]
        y=np.linspace(0,1,PB)[:,None,None];dc=1-np.clip((y-.02)/.6,0,1)**2*(3-2*np.clip((y-.02)/.6,0,1));z=e*(1-sk)+S0*sk;z=z*(1-m*dc)+row[None]*m*dc;w=np.linspace(0,1,14)[:,None,None];z[:14]=e[:14]*(1-w)+z[:14]*w;g[1280:]=z.clip(0,255).astype(np.uint8)
    u=g[1340:].astype(np.float32);w=np.clip((np.arange(len(u))-18)/40,0,1)[:,None,None];g[1340:]=(u*(1-w)+cv2.GaussianBlur(cv2.resize(u,None,fx=.125,fy=.125,interpolation=3),(0,0),4,borderType=cv2.BORDER_REPLICATE).repeat(8,0).repeat(8,1)[:len(u),:u.shape[1]]*w).astype(np.uint8) if 0 else (u*(1-w)+cv2.blur(cv2.GaussianBlur(u,(0,0),12),(1,41))*w).astype(np.uint8)      # отражённую бороду в самом низу размываем
    q=g[1262:1298].astype(np.float32);w=np.exp(-.5*((np.arange(36)-18)/7)**2)[:,None,None];g[1262:1298]=(q*(1-w)+cv2.GaussianBlur(q,(0,0),3)*w).astype(np.uint8)      # шов мягче
    g=cv2.copyMakeBorder(g,60,0,PS,PS,cv2.BORDER_REPLICATE)
    for a,b_,w in((slice(0,PS),PS,np.linspace(1,0,PS)),(slice(-PS,None),g.shape[1]-PS-1,np.linspace(0,1,PS))):      # края: стена и ткань продолжаются мягко, без полос
        c=g[:,[b_]].astype(np.float32);s=cv2.GaussianBlur(cv2.medianBlur(g[:,[b_]],5) if 0 else c,(1,121),24).reshape(-1,1,3);c=cv2.GaussianBlur(c,(1,9),2).reshape(-1,1,3);w=np.clip(w*2.2,0,1)[None,:,None];g[:,a]=(c*(1-w)+s*w).astype(np.uint8)
    return g
def cam(f,k,dy=0,rot=0):
    f=pad(f,k);z=S*ZB[k]*PZ[k];cx=CX[k]+PS;y0=TOPY[k]
    if PZ[k]!=1:y0=TOPY[k]+(HT[k]-TOPY[k])*(1-1/PZ[k])*.72       # наезд от макушки: волосы не режутся
    M=np.float32([[z,0,W/2-z*cx],[0,z,-z*(y0+60)+dy*S]])
    if rot:R=cv2.getRotationMatrix2D((W/2,H*.62),rot,1+.12*rot/7);M=(np.vstack([R,[0,0,1]])@np.vstack([M,[0,0,1]]))[:2].astype(np.float32)
    return cv2.warpAffine(f,M,(W,H),flags=cv2.INTER_LANCZOS4 if not rot else cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
def draw(f,k):
    t=k/30
    if H0<=k<H1:return base(HOOK[k-H0]).copy()
    if k<len(OFF):
        a,b=OFF[k],OFF[k-1] if k else 320;ra,rb=ROT[k],ROT[k-1] if k else 9;n=max(1,min(14,int((b-a)*S/6)))
        fr=np.mean([cam(f,k,a+(b-a)*.4*q/n,ra+(rb-ra)*.4*q/n).astype(np.float32) for q in range(n)],0).astype(np.uint8)
    else:fr=cam(f,k)
    for a,b,fn in EV:
        if a-1e-6<=t<b-1e-6 and not (fn is hook_ins and k<4):fn(fr,t)
    for a,b,x in SUB:
        if a-1e-6<=t<b-1e-6:
            if x=='недосказанность':lay(fr,B1)
            elif x=='продаёт':lay(fr,B2)
            elif x[0]!='#':lay(fr,LG.get(x) or LS[x])
            break
    return fr
if sys.argv[1]=='--still':
    c=cv2.VideoCapture(SRC)
    for t in map(float,sys.argv[2].split(',')):
        k=f30(t);c.set(1,int(FI[k]));cv2.imwrite(f'rf/st_{t}.png',draw(c.read()[1],k))
    sys.exit()
# ---------- звук ----------
rd=lambda p,*x:np.frombuffer(sp.run(['ffmpeg','-v','error',*x,'-i',p,'-ac','2','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout,np.float32).reshape(-1,2).copy()
def wr(p,v):sp.run(['ffmpeg','-v','error','-y','-f','f32le','-ac','2','-ar',str(SR),'-i','-','-c:a','pcm_f32le',p],input=v.astype(np.float32).tobytes(),check=True)
if sys.argv[1]!='--video':
    a=rd(SRC);A=[]
    for q,(s,e) in enumerate(AS):
        x=a[f30(s)*1600:f30(e)*1600].copy();r=np.linspace(0,1,384)[:,None];x[:384]*=r;x[-384:]*=r[::-1];A.append(x)
        if q==0:A.append(np.zeros((NH*1600,2),np.float32))
    v=np.concatenate(A);assert abs(len(v)-N*1600)<1700,(len(v),N*1600);v=np.pad(v,((0,max(0,N*1600-len(v))),(0,0)))[:N*1600];wr('voice.wav',v)
    print(sp.run(['python3','/home/claude/reels-temp/tools/mix_fon.py','voice.wav','aud0.wav'],capture_output=True,text=True).stdout.strip())
    m=rd('aud0.wav');m=np.pad(m,((0,max(0,N*1600-len(m))),(0,0)))[:N*1600];g=np.ones(len(m));t=np.arange(len(m))/SR;h0,h1=H0/30,H1/30
    g=10**(np.interp(t,[h0-.02,h0+.25,h1-.3,h1],[0,6.5,6.5,0])/20)                     # в паузе с роликом фон выходит вперёд
    o=rd('oyt.mp4','-t','17');kk=np.concatenate([o[k*1600:(k+1)*1600] for k in HOOK]);wr('_k.wav',kk);kk=rd('_k.wav','-af','highpass=f=2600,highpass=f=2600') if 0 else np.frombuffer(sp.run(['ffmpeg','-v','error','-i','_k.wav','-af','highpass=f=2600,highpass=f=2600,volume=21dB,alimiter=limit=0.16:level=disabled','-f','f32le','-'],capture_output=True).stdout,np.float32).reshape(-1,2).copy()
    r=np.ones(len(kk));r[:1200]=np.linspace(0,1,1200);r[-2400:]=np.linspace(1,0,2400);m*=g[:,None];m[H0*1600:H0*1600+len(kk)]+=kk*r[:,None];wr('_m.wav',m);sp.run(['ffmpeg','-v','error','-y','-i','_m.wav','-af','alimiter=limit=0.80:level=disabled:attack=2:release=40','-c:a','pcm_f32le','aud.wav'],check=True);m=rd('aud.wav')
    db=lambda z:round(20*np.log10(np.sqrt((z**2).mean())+1e-9),1);print('вставка',db(m[H0*1600:H1*1600]),'дБ, готовка',db(kk),'дБ, речь',db(m[H1*1600:]))
    if sys.argv[1]=='--audio':sys.exit()
def part(j,k0,k1):
    c=cv2.VideoCapture(SRC);c.set(1,int(FI[k0]));cur=int(FI[k0])-1;f=None
    enc=sp.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r','30','-i','-','-c:v','libx264','-threads','1','-crf','17','-preset','veryfast','-vf','scale=out_color_matrix=bt709','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-pix_fmt','yuv420p',f'_p{j}.mp4'],stdin=sp.PIPE)
    for k in range(k0,k1):
        while cur<FI[k]:
            ok,z=c.read()
            if not ok:break
            f=z;cur+=1
        enc.stdin.write(draw(f,k).tobytes())
    enc.stdin.close();enc.wait()
import multiprocessing as mp
OUT=sys.argv[2] if sys.argv[1]=='--video' else sys.argv[1]
cv2.setNumThreads(1);E=[N*q//4 for q in range(5)];pr=[mp.get_context('fork').Process(target=part,args=(q,E[q],E[q+1])) for q in range(4)];[p.start() for p in pr];[p.join() for p in pr];assert all(p.exitcode==0 for p in pr)
open('_l.txt','w').write(''.join(f"file '_p{q}.mp4'\n" for q in range(4)))
sp.run(['ffmpeg','-v','error','-y','-f','concat','-i','_l.txt','-i','aud.wav','-map','0:v','-map','1:a','-c:v','copy','-c:a','aac','-b:a','192k','-movflags','+faststart',OUT],check=True);print('кадров',N)
