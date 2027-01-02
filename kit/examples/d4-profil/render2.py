import json,subprocess,sys,re,cv2,numpy as np
from concurrent.futures import ThreadPoolExecutor
from PIL import Image,ImageDraw,ImageFont
sys.path.append('../d4')
import ui2 as U,parts,ui
cv2.setNumThreads(1);W,H=1080,1920;FN='/home/claude/reels-temp/kit/fonts/Montserrat-700.ttf'
PL=json.load(open('plan.json'));segs=[s[:2] for s in PL['segs']];wd=PL['words'];TAIL=0
o2s=[f for a,b in segs for f in range(a,b)];NV=len(o2s);N=NV+TAIL;CUT=np.cumsum([0]+[b-a for a,b in segs]).tolist()
def T(word,k=0,after=0):
    q=[w['t'] for w in wd if w['w']==word and w['t']>=after];return int(round(q[k]*30))
S1=49.0
# ---- титры: «текст#сколько слов»
TXT="""и твой блог#3|готов#1|на 20%#3|дальше#1|в шапке профиля#3|напиши своё имя#3|и чем ты#3|занимаешься#1|а в описании#3|чем ты можешь#3|быть полезен#2|свои результаты#2|в цифрах#2|и как с тобой#4|связаться#1|и твой блог#3|готов уже#2|на 40%#3|в актуальных#2|расскажи#1|кто ты#2|покажи#1|результаты#1|своих клиентов#2|и объясни#2|что ты продаёшь#3|и это уже#3|60%#2|следующий этап#2|это рилсы#2|у тебя должен#3|быть формат#2|который люди#2|узнают#1|и который#2|приводит к тебе#3|твоих людей#2|и это уже#3|80%#2|и последнее#2|самое важное#2|это воронка#2|продаж#1|после твоего#2|рилса#1|у человека#2|должен#1|начаться путь#2|который#1|доведёт его#2|до покупки#2|и только тогда#3|твой блог#2|будет готов#2|на 100%#3|я так#2|заработал#1|13 миллионов#2|рублей#1|на блоге#2|в 7 тысяч#3|подписчиков#1|и после этого#3|тебе останется#2|всего лишь#2|приводить#1|новых людей#2|через рилсы#2|а на сколько#3|процентов#1|готов#1|твой блог#2|я сделал тест#3|поэтому#1|ты легко можешь#3|это проверить#2|в этом тесте#3|10 вопросов#2|за минуту#2|ты увидишь#2|самое главное#2|что нужно сделать#3|именно тебе#2|поэтому#1|просто напиши#2|слово#1|«БЛОГ»#1|в комментариях#2|и я скину#3|тебе его#2|бесплатно#1"""
i=next(k for k,w in enumerate(wd) if w['t']>4.15);CH=[];nz=lambda s:re.sub(r'[^а-я ]','',s.lower().replace('ё','е')).split()
for ph in TXT.split('|'):
    t,n=ph.split('#');n=int(n);g=' '.join(w['w'] for w in wd[i:i+n]).replace('блок','блог').replace('релса','рилса')
    if not re.search(r'\d',t):assert ' '.join(nz(t))==g,(t,g)
    else:pass
    CH.append([max(0,int(round(wd[i]['t']*30))),t]);i+=n
assert i==len(wd)
for c in CH:
    for x in CUT:
        if 0<abs(c[0]-x)<=4:c[0]=x
# ---- события
F_av=T('фото');P1=CH[0][0];F20=T('двадцать')-2;PR2=T('дальше');PR2=min(CUT,key=lambda c:abs(c-PR2));F_nm=T('свое');F_l1=T('чем',1);F_l2=T('свои');F_l3=T('как');P2=min(CUT,key=lambda c:abs(c-T('и',0,14.05)));F40=T('сорок')-2
PR3=min(CUT,key=lambda c:abs(c-T('актуальных')));H1=T('кто');H2=T('результаты',1);H3=T('что');P3=min(CUT,key=lambda c:abs(c-int(21.84*30)));F60=T('шестьдесят');GR=min(CUT,key=lambda c:abs(c-T('следующий')));P4=min(CUT,key=lambda c:abs(c-int(29.75*30)));F80=T('восемьдесят');CT=min(CUT,key=lambda c:abs(c-int(31.67*30)))
P5=min(CUT,key=lambda c:abs(c-int(39.07*30)));F100=T('сто');MN=min(CUT,key=lambda c:abs(c-int(42.0*30)));FM=T('тринадцать');F7=T('блоге',0,43);P6=min(CUT,key=lambda c:abs(c-int(45.92*30)));FULL=min(CUT,key=lambda c:abs(c-int(48.1*30)));CARD=T('сделал');WB=T('блок',0,58.3);KEND=NV
GC=[GR+int(round(v*(P4-GR-40)/5)) for v in range(6)]
Q1=T('воронка');_qa,_qb=T('после',0,33)-6,T('начаться');QF=[int(round(_qa+(_qb-_qa)*v/9)) for v in range(10)];Q2=T('его',0,36)
if __name__=="__main__":print({k:round(v/30,2) for k,v in dict(F_av=F_av,P1=P1,F20=F20,PR2=PR2,F_nm=F_nm,F_l1=F_l1,F_l2=F_l2,F_l3=F_l3,P2=P2,F40=F40,PR3=PR3,H1=H1,H2=H2,H3=H3,P3=P3,F60=F60,GR=GR,P4=P4,F80=F80,CT=CT,P5=P5,F100=F100,MN=MN,FM=FM,F7=F7,P6=P6,FULL=FULL,CARD=CARD,WB=WB).items()})
# ---- панель: размеры автора, всё поднято на 103 (720), чтобы губы не ушли под интерфейс
SH=154;PH=872;VY=852;FD=58;L={}
def lay(k,f):
    if k not in L:L[k]=f()
    return L[k]
cutp=lambda a:np.pad(a[SH:],((0,max(0,PH-(990-SH))),(0,0),(0,0)))[:PH]
def prof(av,nm,l,h):return lay(('p',av,nm,l,h),lambda:cutp(U.profile(av,nm,l,h)))
def pyr(n,full=False,late=False):return lay(('y',n,full,late),lambda:cutp(U.pyr(n,full,late)))
yy,xx=np.mgrid[0:PH//4,0:W//4].astype(np.float32);yy=yy*4+2;xx=xx*4+2
up=lambda a:cv2.resize(a,(W,PH),interpolation=cv2.INTER_LINEAR)
def capsule(x0,y0,x1,y1,soft):
    r=(y1-y0)/2;cy=(y0+y1)/2;dx=np.maximum(np.maximum(x0+r-xx,xx-(x1-r)),0);d=np.hypot(dx,yy-cy)-r;return up(1/(1+np.exp(np.clip(d/soft*2.2,-60,60))))[...,None]
def wipe(p,box,age,name=False):
    if not 0<=age<7:return p
    x0,y0,x1,y1=box;c=(y0+y1)/2;ry=slice(int(y0)+(3 if name else 1),int(y1)+6);ln=p[ry].max(2);cc=np.where(ln[:,int(x0)-4:int(x0)+660].max(0)>60)[0];x1=int(x0)-4+(cc[-1] if len(cc) else 300)+8
    H_=([176,166,128,54] if name else [134,92,32,0])[min(age,3)];s=([26,24,20,11] if name else [24,20,9,5])[min(age,3)];o=([1,1,1,.8] if name else [1,1,1,0])[min(age,3)]
    if age>=(3 if name else 2):   # дальше светятся сами буквы: маска только этой строки, без обрезанных краёв
        t=np.zeros((int(y1-y0)+90,int(x1-x0)+120),np.float32);oy,ox=int(y0)-42,int(x0)-50;t[ry.start-oy:ry.stop-oy]=np.clip((p[ry,ox:ox+t.shape[1]].max(2)-60)/120,0,1);g=(cv2.GaussianBlur(t,(0,0),6)*2.6+cv2.GaussianBlur(t,(0,0),2.5)*1.2).clip(0,1)*[0,0,.9,.95,.7,.4,.16][age];p=p.copy();q=p[oy:oy+t.shape[0],ox:ox+t.shape[1]];q[:]=q*(1-g[...,None])+255*g[...,None]
    if age>3 or o==0:return p
    a=capsule(x0-22,c-H_/2,x1+26,c+H_/2,s)*o;return p*(1-a)+255*a
def fill(n,age,full=False,late=False):
    b=pyr(n,full,late)
    if age>12:return b
    if full:
        if age>3:return b
        g=[1,.42,.16,.05][age];m=(b.max(2)>90).astype(np.float32);w1=cv2.GaussianBlur(cv2.dilate(m,np.ones((27,27))),(0,0),15)[...,None];w2=cv2.GaussianBlur(cv2.dilate(m,np.ones((61,61))),(0,0),55)[...,None]
        o=b+w2*g*np.array((215,70,0),np.float32);o=o*(1-w1*g)+w1*g*np.array((252,236,12),np.float32);c=capsule(371*1.5-118,416*1.5-SH-62,371*1.5+122,416*1.5-SH+62,14)*(1 if age==0 else 0);o=o*(1-c)+255*c
        if age==0:M=np.float32([[1.1,0,-.1*370*1.5],[0,1.1,-.1*(400*1.5-SH)]]);o=cv2.warpAffine(o.astype(np.float32),M,(W,PH),borderMode=cv2.BORDER_REPLICATE)
        if age:
            t=(b.min(2)>225).astype(np.float32);t=cv2.GaussianBlur(cv2.dilate(t,np.ones((9,9))),(0,0),9)[...,None]*[0,.9,.5,.2][age];o=o*(1-t)+255*t
        return o
    p=pyr(n-1,late=None if n==4 else False);m=(np.abs(b-p).max(2)>7).astype(np.float32);m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((9,9)));w=[.95,.68,.46,.32,.2,.11,.05][age] if age<7 else 0;ys,xs=np.where(m>0);x0,x1,y0,y1=xs.min(),xs.max(),ys.min(),ys.max();k=[1.05,1.035,1.02,1.008][age] if age<4 else 1
    o=b*(1-m[...,None]*w)+m[...,None]*w*np.array((255,238,246),np.float32)
    if 2<=age<=10:   # пологий блик «\\», слева направо
        u=(age-2)/8;X=(np.arange(W)[None,:]-x0)/(x1-x0);Y=(np.arange(PH)[:,None]-y0)/(y1-y0);q=X-(u*1.25-.25)-Y*.24;s=np.exp(-(q/.055)**2)*.5*(1-.5*u);o=o+(255-o)*(m*s)[...,None]
    if k>1:
        M=np.float32([[k,0,(1-k)*(x0+x1)/2],[0,k,(1-k)*(y0+y1)/2]]);mm=cv2.warpAffine(m,M,(W,PH))[...,None];oo=cv2.warpAffine(o.astype(np.float32),M,(W,PH));o=p*(1-mm)+oo*mm
    return o
def box(l):return (209*1.5,232*1.5-SH,560*1.5,256*1.5-SH) if l<0 else (80*1.5,((369,394,418.5,443)[l]-16)*1.5-SH,(400,420,435,175)[l]*1.5,((369,394,418.5,443)[l]+4)*1.5-SH)
# сетка: настоящие обложки, размер и порядок автора
GM=[(int(x*1.5),int(y*1.5)-SH,264,306) for y in(200,409) for x in(88,268,444)]
def grid():
    im=Image.new('RGB',(W,PH));XR={2:.17};CYc=[.41,.36,.45,.28,.35,.38]
    for i,(x,y,w,h) in enumerate(GM):
        p=Image.open('../d4/g/'+parts.IDS[i]+'.jpg').convert('RGB');l=int(p.width*XR.get(i,.012));s=int(p.width*.988)-l;hh=int(s*h/w);c=int(np.clip(p.height*CYc[i]-hh/2,0,p.height-hh));im.paste(parts.sharp(p.crop((l,c,l+s,c+hh)).resize((w,h),Image.LANCZOS)),(x,y));X,Y=x+w-42,y+12
        if i<3:
            t=Image.new('RGBA',(120,120),(0,0,0,0));e=ImageDraw.Draw(t);e.rounded_rectangle((40,8,80,20),5,fill='white');e.polygon([(47,20),(73,20),(77,50),(43,50)],fill='white');e.rounded_rectangle((30,50,90,62),6,fill='white');e.polygon([(56,62),(64,62),(60,108)],fill='white');t=t.rotate(-38,resample=Image.BICUBIC).resize((36,36),Image.LANCZOS);im.paste(t,(X,Y-4),t)
        else:
            t=Image.new('RGBA',(104,104),(0,0,0,0));e=ImageDraw.Draw(t);e.rounded_rectangle((6,6,98,98),24,fill='white');e.polygon([(40,30),(40,74),(76,52)],fill=(20,20,20));t=t.resize((27,27),Image.LANCZOS);im.paste(t,(X+5,Y),t)
    return np.asarray(im)[...,::-1].astype(np.float32)
GA=grid()
# воронка: запись его настоящего теста (site.js), прокрутка рывками, как у автора
SITE=[cv2.resize(cv2.imread(f'site/s{k:02d}.png'),(1080,1938),interpolation=cv2.INTER_AREA).astype(np.float32) for k in range(10)];_l=cv2.imread('site/long.png');SITE.append(cv2.resize(_l,(1080,int(_l.shape[0]*1080/1170)),interpolation=cv2.INTER_AREA).astype(np.float32))
def _strip():
    P=[SITE[0][:1812],SITE[5][178:1366],SITE[9][178:1474],SITE[10][178:]];o=P[0];Y=[0]
    for q in P[1:]:
        k=30;t=np.linspace(0,1,k)[:,None,None];Y.append(len(o)-k);o=np.concatenate([o[:-k],o[-k:]*(1-t)+q[:k]*t,q[k:]])
    return o,Y
STR,SY=_strip()
ST=[(CT,0),(CT+9,770),(T('после',0,33)-4,SY[1]-10),(T('должен',0,35)-4,SY[2]-10),(T('который',0,36)-3,SY[3]+105),(T('его',0,37)-4,SY[3]+1022)]
def site(n):
    y=0.
    for f,v in ST[1:]:
        t=(n-f)/13.
        if t>0:t=min(t,1);y=y+(v-y)*(1-(1-t)**3) if t<1 else float(v)
    y=int(round(min(y,len(STR)-PH)));g=np.clip((np.arange(PH)-700)/70,0,1)[:,None,None];return STR[y:y+PH]*(1-g)
def panel(n):
    if n<P1:return prof(n>=F_av,False,0,0)
    if n<PR2:return fill(1,n-F20) if n>=F20 else pyr(0)
    if n<P2:
        E=((-1,F_nm),(0,F_l1),(1,F_l2),(2,F_l3),(3,F_l3+5));l=sum(n>=f for _,f in E[1:]);p=prof(True,n>=F_nm,l,0)
        for k,f in E:p=wipe(p,box(k),n-f,k<0)
        return p
    if n<PR3:return fill(2,n-F40) if n>=F40 else pyr(1)
    if n<P3:return prof(True,True,4,sum(n>=f for f in(H1,H2,H3)))
    if n<GR:return fill(3,n-F60) if n>=F60 else pyr(2)
    if n<P4:
        p=np.zeros_like(GA)
        for (x,y,w,h),f in zip(GM,GC):
            if n>=f:p[y:y+h,x:x+w]=GA[y:y+h,x:x+w]
        for (x,y,w,h),f in zip(GM,GC):
            a=n-f
            if 0<=a<7:
                k=[1,.76,.44,.2,.08,.03,0][a];d=np.hypot((xx-(x+w*(.55+a*.03)))/(w*.78),(yy-(y+h/2))/(h*.53));m=up(np.clip((1.2-d)*1.9,0,1))[...,None]*k;p=p*(1-m)+255*m
        return p
    if n<CT:return fill(4,n-F80) if n>=F80 else pyr(3,late=None)
    if n<P5:return site(n)
    return fill(5,n-F100,True) if n>=F100 else pyr(4,late=True)
# ---- видео: кадр по лицу
LF={int(v[0]):v[1:] for v in np.load('face.npy')};Z1,Z2=2.2,2.2;KS=1440/540;cap_=dict(np.load('cap.npy').tolist())
def near(f):return LF[min(LF,key=lambda k:abs(k-f))]
ZM=min(CUT,key=lambda c:abs(c-int(53.9*30)));zz=lambda o:2.6 if o>=ZM else Z2 if o>=FULL else Z1   # «за минуту»: смена плана на стыке
PX=np.zeros(NV);PY=np.zeros(NV);ROOM=[]
for s,(a,b) in enumerate(segs):
    o=CUT[s];full=o>=FULL;z=zz(o);rm=540-W/z;q=np.array([near(f) for f in range(a,b)]);cx=np.median(q[:,0]);bx=float(np.clip(cx-W/2/z,0,rm));cp=np.percentile([cap_[f] for f in range(a,b) if f in cap_],8 if full else 1);by=10. if full else max(0,cp-66/z);rx=ry=0.
    if s and o not in(FULL,ZM):
        p=near(segs[s-1][1]-1);c=near(a);rx=PX[o-1]+c[0]-p[0]-bx;ry=PY[o-1]+c[1]-p[1]-by
    t=np.arange(b-a)/36.;k=np.where(t<1,.5+.5*np.cos(np.pi*np.minimum(t,1)),0)
    X=bx+rx*k;tl=max(36,b-a-4) if abs(ry)*z/1.5>12 else 36;ky=np.arange(b-a)/tl;ky=np.where(ky<1,.5+.5*np.cos(np.pi*np.minimum(ky,1)),0);Y=by+ry*ky;PX[o:CUT[s+1]]=np.clip(X,0,rm);PY[o:CUT[s+1]]=np.clip(Y,0,960-(H if full else H-VY)/z)
for s in range(1,len(segs)):   # край кадра не дал выровнять: подводим конец прошлого куска
    o=CUT[s]
    if o in(FULL,ZM):continue
    c=near(segs[s][0]);p=near(segs[s-1][1]-1);z=zz(o);w=np.clip(p[0]-c[0]+PX[o],0,540-W/z)-PX[o-1]
    if abs(w)*z/1.5>3:
        m=min(36,o-CUT[s-1]);t=np.arange(1,m+1)/m;PX[o-m:o]+=w*(.5-.5*np.cos(np.pi*t))
    if __name__=="__main__":
        dx,dy=[((c[k]-Q[o])-(p[k]-Q[o-1]))*z/1.5 for k,Q in((0,PX),(1,PY))]
        if abs(dx)>4 or abs(dy)>4:print('стык',round(o/30,2),round(dx,1),round(dy,1))
if __name__=="__main__":print('лицо x при 1080:',[round(float(np.median([(near(f)[0]-PX[CUT[s]+k])*zz(CUT[s]) for k,f in enumerate(range(*segs[s]))]))) for s in range(len(segs))])
if __name__=='__main__':print('сдвиг кадра по вертикали, px(720)/кадр макс:',round(float(np.abs(np.diff(PY))[[i for i in range(NV-1) if i+1 not in CUT]].max()*Z1/1.5),2))
wl=np.load('wall.npy');WF=wl[:,0].astype(int);WG=np.maximum(wl[:,1:4],0);WG=np.array([v if v.min()>150 else [0,0,0] for v in WG]);TG=np.array([209,233,240.])
GN=[]
for a,b in segs:
    v=WG[(WF>=a)&(WF<b)];v=v[v[:,0]>0];GN.append(TG/np.median(v,0))
GF={}
for (a,b),g0 in zip(segs,GN):
    i0=np.where((WF>=a)&(WF<b))[0];v=WG[i0];med=np.median(v[v[:,0]>0],0)
    if len(v)<5 or (np.abs(v-med).max()>32):continue
    J=[0]+(np.where(np.abs(np.diff(v,axis=0)).max(1)>4)[0]+1).tolist()+[len(v)]
    for p,q in zip(J,J[1:]):
        u=v[p:q];w=min(4,(len(u)-1)//2)
        u=np.stack([np.convolve(np.pad(u[:,c],w,'edge'),np.ones(2*w+1)/(2*w+1),'valid') for c in range(3)],1)
        for f,y in zip(WF[i0][p:q],u):GF[int(f)]=TG/y
def crop(s,x,sf=-1,n=0):
    z=zz(CUT[s]);y0=PY[min(n,NV-1)];x0=PX[min(n,NV-1)]
    hh=H if CUT[s]>=FULL else H-VY
    f=cv2.warpAffine(x,np.float32([[z/KS,0,-x0*z],[0,z/KS,-y0*z]]),(W,hh),flags=cv2.INTER_AREA if z/KS<.7 else cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE).astype(np.float32)
    return f*GF.get(sf,GN[s])
# ---- титры
FS='/home/claude/edit/d4b/sub.ttf'
def text(t,size,tr,xs=.95,font=FS,Hh=170,base=120):
    k=ImageFont.truetype(font,int(round(size*3)));w=(sum(k.getlength(c)+tr*3 for c in t)-tr*3);im=Image.new('L',(int(w)+240,Hh*3),0);d=ImageDraw.Draw(im);x=120
    for c in t:
        g=Image.new('L',im.size,0) if 0 else None;d.text((x,base*3),c,font=k,fill=255,anchor='ls');x+=k.getlength(c)+tr*3
    nw=int(round(im.width*xs/3));a=np.asarray(im.resize((nw,Hh),Image.LANCZOS),np.float32)/255;o=np.zeros((Hh,W),np.float32);x0=(W-nw)//2;o[:,max(0,x0):max(0,x0)+min(W,nw)]=a[:,max(0,-x0):max(0,-x0)+min(W,nw)];return o[...,None],w*xs/3
SUBY1,SUBY2=672*3//2-SH,1492;SB={}
for f_,t in CH:SB[t,f_>=FULL]=text(t,75 if f_>=FULL else 62.2,-7.4 if f_>=FULL else -6.1)
MB=U.K+'Montserrat-700.ttf';TT=[text('ПРОКАЧАЙ СВОЙ ПРОФИЛЬ',57.5,-6.1,1,MB),text('ЗА 5 ШАГОВ',57.5,-5.6,1,MB)]
if __name__=="__main__":print('ширина титров макс',max((round(v[1]/1.5),t[0]) for t,v in SB.items()),'заголовок',[round(v[1]/1.5) for v in TT]);print('короткие',[(t,round((b[0]-f)/30,2)) for (f,t),b in zip(CH,CH[1:]+[[NV,'']]) if b[0]-f<8])
def put(fr,a,base,col=255.,sh=0):
    y=base-120;r=fr[y:y+a.shape[0]]
    if sh:
        s=cv2.GaussianBlur(a,(0,0),9)[...,None]*sh;r*=(1-np.minimum(s*1.5,.8))
    r[:]=r*(1-a)+np.asarray(col,np.float32)*a
BG=text('блог',168,-13.2,.97,Hh=230,base=170)[0][...,0];BG=np.pad(BG,((110,110),(0,0)));BGL=cv2.GaussianBlur(BG,(0,0),30)[...,None];BGS=cv2.GaussianBlur(BG,(0,0),9)[...,None]
CARDS=np.asarray(Image.open('card.png'))[...,::-1].astype(np.float32);CX=(W-CARDS.shape[1])//2;CYY=int(93*1.5)
def headmask(f):
    """голова и руки против светлой стены"""
    h=620;g=f[:h];e=np.concatenate([g[:,4:64],g[:,1016:1076]],1);w=cv2.GaussianBlur(np.median(e,1).reshape(h,1,3),(1,0),0,sigmaY=14) if 0 else np.stack([np.convolve(np.pad(np.median(e[...,c],1),20,'edge'),np.ones(41)/41,'valid') for c in range(3)],1)[:,None];d=np.abs(cv2.GaussianBlur(g,(0,0),1.5)-w).max(2);a=np.clip((cv2.erode(d,np.ones((5,5)))-44)/44,0,1);hard=(a>.5).astype(np.uint8);hard=cv2.morphologyEx(hard,cv2.MORPH_CLOSE,np.ones((25,25)));n,lb,st,_=cv2.connectedComponentsWithStats(hard)
    k=np.zeros_like(a)
    for i in range(1,n):
        if st[i,4]>2500 and st[i,1]+st[i,3]>=h-2:
            q=np.pad((lb==i).astype(np.uint8),((0,0),(1,1)));q[-1]=1;cn,_=cv2.findContours(q,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE);z=np.zeros_like(q);cv2.drawContours(z,cn,-1,1,-1);z[-1]=z[-2];k[z[:,1:-1]>0]=1
    inn=cv2.erode(k,np.ones((15,15)));return np.maximum(np.minimum(a,cv2.GaussianBlur(cv2.dilate(k,np.ones((5,5))),(0,0),1.5)),inn)[...,None]
IG=None
NF='/home/claude/edit/fonts_try/ttf2/bebas-neue-latin-400-normal.ttf'
def igi(s,w):
    q=4;im=Image.new('L',(int(s*q)+8,int(s*q)+8),0);d=ImageDraw.Draw(im);S=s*q;o=4;d.rounded_rectangle((o,o,o+S-1,o+S-1),S*.27,outline=255,width=int(w*q));d.ellipse((o+S*.26,o+S*.26,o+S*.74,o+S*.74),outline=255,width=int(w*q));d.ellipse((o+S*.70,o+S*.17,o+S*.82,o+S*.29),fill=255);return np.asarray(im.resize((im.width//q,im.height//q),Image.LANCZOS),np.float32)/255
def nick(h):
    k=ImageFont.truetype(NF,int(h/.7*4));t='SIKALIEVV';w=int(k.getlength(t))+int(h*4*1.25);im=Image.new('L',(w+20,int(h*4)+24),0);d=ImageDraw.Draw(im);d.text((int(h*4*1.16)+6,int(h*4)+10),t,font=k,fill=255,anchor='ls');g=Image.new('L',(600,600),0);ImageDraw.Draw(g).text((60,420),'@',font=ImageFont.truetype(NF,400),fill=255,anchor='ls');g=g.crop(g.getbbox()).resize((int(h*4*1.02),int(h*4)),Image.LANCZOS);im.paste(g,(4,10));return np.asarray(im.resize((im.width//4,im.height//4),Image.LANCZOS),np.float32)/255
I1,N1=igi(58,5.6),nick(24);I2,N2=igi(155,15),nick(33);I3,N3=igi(49,4.8),nick(20)
def over(f,a,x,y,col=255.,o=1,sh=0):
    a=a[...,None]*o;h,w=a.shape[:2];r=f[y:y+h,x:x+w]
    if sh:
        s=cv2.GaussianBlur(np.pad(a[...,0],24),(0,0),7)[...,None]*sh;q=f[y-24:y+h+24,x-24:x+w+24];q*=1-np.minimum(s,.72)
    r[:]=r*(1-a)+np.asarray(col,np.float32)*a
def grad(a,ph):
    h,w=a.shape;Y,X=np.mgrid[0:h,0:w]/float(h);t=np.clip(((X-.5)*np.cos(ph)+(Y-.5)*np.sin(ph))*.95+.5,0,1);C=np.array([(40,178,255),(70,45,245),(150,20,225),(235,35,150)],np.float32);return np.stack([np.interp(t,[0,.35,.65,1],C[:,k]) for k in range(3)],-1)
BW=[0,285,560,CT,P5,FULL,NV]   # знак и ник НЕ ставим: Ахмед 02.01.2027, «мы должны это выложить в Reels»
def mark(f,n):
    """значок и ник, как у автора: справа вверху, потом слева у головы, и так по кругу"""
    s=max(i for i,b in enumerate(BW[:-1]) if b<=n);t=n-BW[s];R_=s%2==0;e=(BW[s+1]-n)/5 if s<5 else 1;o=min(1,(t+1)/5,e) if s else min(1,t/12,e);y=int((325 if R_ else 704)*1.5)-SH;sh=0 if R_ and n<FULL else .95
    c=255.;k=np.clip(min(t-66,136-t)/12,0,1) if s==0 else 0
    if k>0:c=255*(1-k)+grad(I1,t*.05)*k
    if n>=FULL and not R_:over(f,I3,63,y,c,o,sh);over(f,N3,61,y+int(56*1.5),255.,o,sh);return
    x=int(662*1.5)-I1.shape[1] if R_ else int(57*1.5);over(f,I1,x,y,c,o,sh);x=int(662*1.5)-N1.shape[1] if R_ else int(57*1.5)-2;over(f,N1,x,y+int(66*1.5),255.,o if n>17 else 0,sh)
def endcard(f,t):
    if t==1:return f*0
    f=f*.07;c=255.;g=np.clip(min(t-16,88-t)/12,0,1)
    def sc(a,k):return cv2.resize(a,None,fx=k,fy=k,interpolation=cv2.INTER_AREA if k<1 else cv2.INTER_CUBIC).clip(0,1)
    k=([.92,.96,1.02,1.07,1.1,1.12,1.11,1.06,.9,.87,.9,.95,.98]+[1]*200)[t-2];q=sc(I2,k)
    if g>0:c=255*(1-g)+grad(q,t*.06)*g
    over(f,q,540-q.shape[1]//2,int(610*1.5)-SH+40-q.shape[0]//2,c)
    if t>=7:
        k=([1.2,1.2,1.16,.97,.94,.95,.98]+[1]*200)[t-7];q=sc(N2,k);over(f,q,540-q.shape[1]//2,int((735+(6 if t<10 else 0))*1.5)-SH+40-q.shape[0]//2)
    return f
def frame(n,x,sf=-1):
    s=int(np.searchsorted(CUT,min(n,NV-1),'right')-1);v=crop(s,x,sf,n)
    if n<FULL:
        fr=np.zeros((H,W,3),np.float32);g=np.clip((np.arange(H-VY)-16)/FD,0,1);g=(g*g*(3-2*g))[:,None,None];fr[VY:]=v*g;p=panel(n);fr[:VY]=p[:VY]
        if n<P1:put(fr,TT[0][0],int(649*1.5)-SH,(73,215,245));put(fr,TT[1][0],int(689*1.5)-SH)
    else:
        fr=v
        if CARD<=n<WB:
            a=headmask(fr)[CYY:CYY+CARDS.shape[0],CX:CX+CARDS.shape[1]];o=min(1,(n-CARD+1)/4);a=cv2.dilate(a,np.ones((3,3)))[...,None] if n-CARD<4 else a;r=fr[CYY:CYY+CARDS.shape[0],CX:CX+CARDS.shape[1]];m=(1-a)*o;r[:]=r*(1-m)+CARDS*m
        if n>=WB:
            o=min(1,(n-WB+1)/12);y=268-170-110;y0=max(0,-y);r=fr[y+y0:y+BGL.shape[0]];g=BGL[y0:];r[:]=r*(1-g*.55*o)+np.array((30,16,255),np.float32)*g*.55*o;b=BG[y0:][...,None]*o;r[:]=r*(1-b)+np.array((4,2,250),np.float32)*b
    t=[c for c in CH if c[0]<=n]
    if t:put(fr,SB[t[-1][1],n>=FULL][0],SUBY1 if n<FULL else SUBY2,sh=0 if n<FULL else .6)
    if n>=NV:fr=endcard(fr,n-NV+1)

    return fr.clip(0,255).astype(np.uint8)
if __name__=="__main__":
    if sys.argv[1]=="none":sys.exit()
    c=cv2.VideoCapture('orig.mov');src=o2s+[min(o2s[-1]+1+min(i,2),6040) for i in range(TAIL)]
    if sys.argv[1]=="still":
        for t in sys.argv[2].split(','):
            n=int(round(float(t)*30));c.set(1,src[n]);cv2.imwrite(f'rf/s_{float(t):05.2f}.jpg',frame(n,c.read()[1],src[n]),[1,93])
        sys.exit()
    enc=subprocess.Popen(f"ffmpeg -v error -y -f rawvideo -pix_fmt bgr24 -s {W}x{H} -r 30 -i - -i mix.wav -vf scale=out_color_matrix=bt709:out_range=tv -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:v libx264 -crf 15 -preset medium -pix_fmt yuv420p -c:a aac -b:a 256k -tag:v avc1 -movflags +faststart {sys.argv[1]}".split(),stdin=subprocess.PIPE)
    ex=ThreadPoolExecutor(4);q=[];fi=-1;x=None
    for n,f in enumerate(src):
        while fi<f:
            ok,y=c.read();fi+=1
            if ok:x=y
        q.append(ex.submit(frame,n,x,f))
        while len(q)>10:enc.stdin.write(q.pop(0).result().tobytes())
    for r in q:enc.stdin.write(r.result().tobytes())
    enc.stdin.close();enc.wait();json.dump([{"t":round(f/30,3),"text":t} for f,t in CH],open('subs.json','w'),ensure_ascii=False,indent=0);print('ok',N,N/30)
