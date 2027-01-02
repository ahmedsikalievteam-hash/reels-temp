# «Инстаграм с нуля» v2.0 — покадровая копия @aymen_berrahma. Координаты референса (720x1280) x1.5
from ui import *
import ui,helv,nat
from ui import _C
V1=json.load(open('v1.json'));C1=json.load(open('v1_cuts.json'));V2=json.load(open('v2.json'));C2=json.load(open('v2_cuts.json'));KK=json.load(open('k.json'));OFF=C2[KK['k2']][0];H1N=C1[KK['k1']][0];H2N=OFF
BKT=(8,8,10);WH=(255,255,255)
# шрифты подогнаны по буквам референса: гротеск = Nimbus Sans Bold, утоньшён; курсив = Cormorant Garamond 600 Italic, вытянут x1.24 и наклонён
CG=K+'cg_600-italic.ttf';_t={}
def text2(t,z,col,ser=False,shadow=0,k_=1):
    key=(t,z,col,ser,shadow,k_)
    if key in _t:return _t[key]
    if ser:
        sz=int(z*1.26*3);fl,fc=font('ft_eb-garamond_latin_500.ttf',sz),font('ft_eb-garamond_cyrillic_500.ttf',sz);im=Image.new('L',(int(sz*(.62*len(t)+2)),int(sz*1.9)),0);d=ImageDraw.Draw(im);x=sz*.6
        for c in t:
            f=fc if 'а'<=c.lower()<='я' or c in 'ёЁ' else fl;d.text((x,sz*1.25),c,font=f,fill=255,anchor='ls',stroke_width=max(0,int(round(sz*.003))));x+=f.getlength(c)+(-.056 if c!=' ' else -.03)*sz
        a=np.array(im).astype(np.float32)/255;a=cv2.warpAffine(a,np.float32([[1,-.03,.03*sz*1.25],[0,1,0]]),(a.shape[1],a.shape[0]));bl=sz*1.25/3;a=cv2.resize(a,(int(a.shape[1]*.80/3),a.shape[0]//3),interpolation=cv2.INTER_AREA)
    else:a,bl=helv.line(t,z,.75,1.07,-.088)
    ys,xs=np.where(a>.1);a=np.pad(a,((0,0),(30*k_,30*k_)));xs=xs+30*k_;x0,x1=max(0,xs.min()-30*k_),min(a.shape[1],xs.max()+30*k_+1);mid=bl-z*(.30 if not ser else .33);H=int(z*(2.1 if ser else 1.7))//2*2;y0=int(mid-H/2);pt_=max(0,-y0);a=np.pad(a,((pt_,H),(0,0)))[y0+pt_:y0+pt_+H,x0:x1];rgb=np.ones(a.shape+(3,),np.float32)*np.array(col[::-1],np.float32)
    if shadow:
        sh=cv2.GaussianBlur(np.pad(a,((int(z*.05)+2,0),(0,0)))[:H],(0,0),shadow)*.72;sh=np.clip(np.maximum(sh,cv2.GaussianBlur(a,(0,0),3*k_)*.5),0,1);A=a+sh*(1-a);rgb=rgb*(a/np.maximum(A,1e-4))[...,None];a=A
    _t[key]=(rgb,a);return _t[key]
def words(js,cuts,off,end):
    st=[c[0] for c in cuts];o=[]
    for w in js:
        f=w['s']*30+.6
        for s in st:
            if abs(f-s)<5 and f<s+2:f=s+1
        if off<=round(f)<end:o.append([w['w'],int(round(f))-off])
    return o
W2=words(V2,C2,OFF,OFF+1602);W2=[[w,1456 if f==1458 else f] for w,f in W2 if not 1421<=f<1456];A2=[[w,138 if w=='больше' else f] for w,f in words(V2,C2,0,H2N)];A1=words(V1,C1,0,H1N);N=1602
def at(w,n=0,L=W2):return [f for x,f in L if x==w][n]
def aft(w,f0,L=W2):return next(f for x,f in L if x==w and f>f0)
ED=[c[0]-OFF for c in C2[KK['k2']:]]+[1602];E1=[c[0] for c in C1[:KK['k1']]]+[H1N];E2=[c[0] for c in C2[:KK['k2']]]+[H2N]
def snp(f,E=ED):
    n=min(E,key=lambda e:abs(e-f));return n if abs(n-f)<=5 else f
S=dict(nach=at('начинать'),ya1=aft('я',at('нуля')),perv=at('первое'),nik=at('ник'),vop=aft('в',at('занимаешься')),p1=at('первая'),p2=at('вторая'),p3=at('третья'),vt=at('второе'),kazh=at('каждый'),povt=aft('и',at('просмотров')),potom=at('потом'),form=at('форматы'),temy=at('темы'),pros=aft('и',at('темы')),vse=aft('и',at('просмотры')),tret=at('третье'),nap=at('написал'),dob=aft('и',at('темах')),chet=at('четвертое')-3,napsl=at('напиши'))
S['inst']=aft('в',S['kazh']);S={k:snp(v) for k,v in S.items()}
# камера референса: отъезд 1.33→1 и наезд 1→1.33, текст едет вместе с кадром
ZO=np.interp(np.arange(80),[0,1,2,3,4,5,6,7,8,9,10,11,12,14,16,18,20,24,28,32,36,40,44,48,52,56,60],[1.333,1.285,1.249,1.22,1.196,1.177,1.161,1.147,1.134,1.124,1.115,1.107,1.099,1.087,1.075,1.067,1.059,1.047,1.036,1.029,1.023,1.018,1.014,1.01,1.006,1.003,1.])
ZI=np.interp(np.arange(80),[0,1,2,3,4,5,6,8,10,13,16,18,22,26,34,48],[1.004,1.058,1.094,1.119,1.143,1.16,1.176,1.2,1.22,1.242,1.25,1.27,1.30,1.315,1.323,1.334])
from scipy.interpolate import PchipInterpolator as _P
_kx=[0,1,2,3,4,6,8,10,13,18,24,32,40,50,60];_t79=np.arange(80)
ZO=np.where(_t79<60,_P(_kx,[1.333,1.285,1.249,1.22,1.196,1.161,1.134,1.115,1.093,1.066,1.045,1.027,1.015,1.005,1.])(np.minimum(_t79,60)),1.)
_ki=[0,1,2,3,4,6,8,10,13,18,24,34,48];ZI=_P(_ki,[1.004,1.058,1.094,1.122,1.143,1.176,1.2,1.22,1.241,1.27,1.297,1.322,1.334])(np.minimum(_t79,48))
AMP=.84   # лицо у него ближе к камере, чем у автора
def zoom(q,mode):
    T={'o':ZO,'i':ZI}.get(mode)
    if T is None:return 1.,0.
    z=1+(T[min(79,max(0,q))]-1)*AMP;z1=1+(T[min(79,max(0,q-1))]-1)*AMP if q>0 else z+(.03 if mode=='o' else 0);return z,abs(z1-z)*.5
class Base:   # его кадр как снят: один лёгкий цвет на всю картинку
    def __init__(s,n):s.n=n;s.c=cv2.VideoCapture(n+'.mp4');s.i=-1;s.k=-1
    def get(s,i):
        if i==s.k:return s.x
        if i<=s.i or i>s.i+30:s.c.set(1,i);s.i=i-1
        while s.i<i:r,x=s.c.read();s.i+=1
        if s.n=='bH1':x=nat.ipad(x,i)
        s.x=nat.nat(x,**nat.KW[s.n]);s.k=i;return s.x

def face(B,i,q,mode,dy=0,cy=960,cx=540,amp=1.):
    """кадр с ним: возвращает картинку и масштаб сцены (по нему же рисуется текст)"""
    z,mb=zoom(q,mode);z=1+(z-1)*amp;mb*=amp;PC[:]=[cx,cy];MB[:]=[mb if mb>.0015 else 0.,mode];f=B.get(i);k=.75*z;M=np.float32([[k,0,cx*(1-z)],[0,k,cy*(1-z)+dy]]);it=cv2.INTER_AREA if k<1 else cv2.INTER_LINEAR
    o=cv2.warpAffine(f,M,(W,HH),flags=it,borderMode=cv2.BORDER_REPLICATE).astype(np.float32)
    if mb>.0015:
        n=min(16,2+int(mb*330))
        for j in range(1,n):
            g=1+mb*j/n*(1 if mode=='o' else -1);M2=np.float32([[k*g,0,cx*(1-z*g)],[0,k*g,cy*(1-z*g)+dy]]);o+=cv2.warpAffine(f,M2,(W,HH),flags=it,borderMode=cv2.BORDER_REPLICATE)
        o/=n
    return o,z
PC=[540.,960.]   # центр камеры этой сцены
MB=[0.,'n']   # смаз текущего кадра: ставит face(), чтобы текст ехал ровно как картинка
def putf(F,s,cx,cy,sc=1.,op=1.,mb=0.,sg=1,pc=(540,960)):
    """плавная вставка: масштаб и место в долях пикселя, смаз вдоль наезда"""
    if op<=0:return
    rgb,al=s;h,w=al.shape;n=1 if mb<=.0015 else min(16,2+int(mb*330));P=AL=0
    hw,hh=w*sc/2*1.06+4,h*sc/2*1.06+4;a,b=max(0,int(cx-hw)-20),max(0,int(cy-hh)-20);c,d=min(F.shape[1],int(cx+hw)+20),min(F.shape[0],int(cy+hh)+20)
    if c<=a or d<=b:return
    p=rgb*al[...,None];fl=cv2.INTER_LINEAR if sc<.97 else cv2.INTER_CUBIC
    for j in range(n):
        g=1+sg*mb*j/n;S_=sc*g;X,Y=pc[0]+(cx-pc[0])*g,pc[1]+(cy-pc[1])*g;M=np.float32([[S_,0,X-(w-1)/2*S_-a],[0,S_,Y-(h-1)/2*S_-b]])
        P=P+cv2.warpAffine(p,M,(c-a,d-b),flags=fl);AL=AL+cv2.warpAffine(al,M,(c-a,d-b),flags=fl)
    AL=np.clip(AL/n,0,1)[...,None]*op;F[b:d,a:c]=F[b:d,a:c]*(1-AL)+np.clip(P/n,0,255)*op
def put(F,s,cx,cy,sc=1.,op=1.,blur=0.,dy=0):putf(F,s,cx,cy+dy,sc,op)
def T(F,t,y,z=70,col=WH,sc=1.,op=1.,p=SANS,sh=None,x=540,cz=1.):
    """текст в координатах сцены; cz — масштаб камеры"""
    if sh is None:sh=10 if col==WH else 0
    zz=int(round(z/2)*2);s_=text2(t,zz*2,col,p==SER,sh*2,2);putf(F,s_,*((PC[0]+(x-PC[0])*cz,PC[1]+(y-PC[1])*cz) if cz!=1 else (x,y)),cz*sc/2,op,MB[0] if cz!=1 else 0.,1 if MB[1]=='o' else -1,(PC[0],PC[1]))
FIX={'четвертое':'четвёртое','твое':'твоё','ее':'её','токе':'ТикТоке','инстаграм':'Инстаграм','инстаграме':'Инстаграме','тик':'','каждый':'каждую','второе':'Второе','потом':'Потом','залетных':'залётных','все':'всё','пятьдесят':'50','тридцать':'30','десять':'10','восемь':'8','двух':'2','кто':'кто-то','то':'','ник':'Ник'}
PUN={'хуки':',','форматы':',','темы':',','директ':'.','нуля':',','главное':':','диагностику':',','день':'.','опыт':'.','маленьких':'.','роликов':'.','просмотров':'.','занимаешься':'.','имя':'.','схеме':'.','хвастаюсь':',','занимаюсь':'.','клиентов':'.','люди':'.','лично':'.','темах':'.','тему':''}
PU2={('ролик','который'):',',('покажет','где'):',',('делать','чтобы'):',',('ты','как'):',',('я','набирал'):',',('изучил',''):'.'}
JOIN={'в','на','с','и','не','я','бы','а','мне','его','её','ее','что','ты','их','за','из','как','тик','о','от','до','мои','кто','по','восемь'}
def groups(ws,end):
    G=[];buf=[];st=None
    for i,(w,f) in enumerate(ws):
        if st is None:st=f
        buf.append(w);nx=ws[i+1][1] if i+1<len(ws) else end
        if i+1<len(ws) and ((w in('тик','восемь','о') and nx-st<15) or (w in JOIN and nx-st<5)) and len(buf)<3 and ws[i+1][0] not in('тридцать','десять','пятьдесят','хуки','хвастаюсь','восемь'):continue
        t=' '.join(x for x in ((b if b=='каждый' and i+1<len(ws) and ws[i+1][0]=='день' else FIX.get(b,b)) for b in buf) if x)
        n_=ws[i+1][0] if i+1<len(ws) else ''
        if t and w in PUN:t+=PUN[w]
        elif t and (w,n_) in PU2:t+=PU2[w,n_]
        if not t and G:G[-1][2]=nx
        elif t:G.append([t,st,nx])
        if t or G:buf=[];st=None
    return G
def sg(L,a,b):return [w for w in L if a<=w[1]<b]
_g={}
def cap(F,key,L,a,b,i,y,z=70,col=WH,cz=1.,big={},grow=False,sh=None):
    if key not in _g:
        _g[key]=groups(sg(L,a,b),b)
        if _g[key] and _g[key][0][1]-a<=9:_g[key][0][1]=a
    for t,s,e in _g[key]:
        if s<=i<e:
            k=next((v for q,v in big.items() if q in t),None);op=1;g=(.93+.09*ease((i-s)/13)) if grow else 1.
            T(F,t,y,k or z,col,g,op,cz=cz,sh=sh);return
CY=1076          # под губами, на бороде (у автора 1047)
SMY=1046         # на карточках — как у автора
# ---------------- карточки
def prof(F,i,nick,name,foll,a,sc=1.,op=1.,y=None,fc=1.,posts='158'):
    key=('pr',nick,name,foll,round(fc,1),posts)
    if key not in _C:
        im=ui_profile(nick,name,foll,fc,posts);_C[key]=spr(im)
    put(F,_C[key],535,(863 if y is None else y),.43*sc,op)
from assets import ava,pt,BK
def ui_profile(nick,name,foll,fc,posts):
    SS=2;im=Image.new('RGBA',(960*SS,420*SS),(0,0,0,0));d=ImageDraw.Draw(im);d.line([(46*SS,34*SS),(24*SS,56*SS),(46*SS,78*SS)],fill=BK,width=5*SS,joint='curve');f6=B_;d.text((88*SS,72*SS),nick,font=font(f6,45*SS),fill=BK,anchor='ls')
    bx,by=806*SS,54*SS;d.arc((bx-19*SS,by-24*SS,bx+19*SS,by+14*SS),180,360,fill=BK,width=4*SS);d.line([(bx-18*SS,by-5*SS),(bx-18*SS,by+8*SS),(bx-25*SS,by+17*SS),(bx+25*SS,by+17*SS),(bx+18*SS,by+8*SS),(bx+18*SS,by-5*SS)],fill=BK,width=4*SS,joint='curve');d.arc((bx-8*SS,by+14*SS,bx+8*SS,by+28*SS),10,170,fill=BK,width=4*SS)
    for k in range(3):d.ellipse(((884+k*16)*SS,51*SS,(891+k*16)*SS,58*SS),fill=BK)
    cx,cy,R=118*SS,246*SS,106*SS;d.ellipse((cx-R,cy-R,cx+R,cy+R),outline=(214,214,219),width=3*SS);r=R-10*SS;a=ava.resize((2*r,2*r),Image.LANCZOS);m=Image.new('L',(2*r,2*r),0);ImageDraw.Draw(m).ellipse((0,0,2*r-1,2*r-1),fill=255);im.paste(a,(cx-r,cy-r),m)
    d.text((266*SS,206*SS),name,font=font(B_,33*SS),fill=BK,anchor='ls')
    for X,a_,b_,al in((266,posts,'публикаций',fc if posts!='0' else 1),(500,foll,'подписчиков',fc),(752,'14','подписок',1)):
        c=tuple(int(255-(255-v)*al) for v in BK);d.text((X*SS,282*SS),a_,font=font(B_,40*SS),fill=c,anchor='ls');d.text((X*SS,324*SS),('подписчика' if b_=='подписчиков' and a_[-1] in '234' else b_),font=font(R_,30*SS),fill=(30,30,34),anchor='ls')
    return im
EMO={'🚀':'1f680','👀':'1f440','💰':'1f4b0','👇':'1f447-1f3fc','🎓':'1f393','💬':'1f4ac','🤝':'1f91d'}
def bline(e,t,z=35):
    SS=2;im=Image.new('RGBA',(1000*SS,60*SS),(0,0,0,0));E=Image.open('em/'+EMO[e]+'.png').convert('RGBA');E=E.crop(E.getbbox());k=42*SS/max(E.size);E=E.resize((int(E.width*k),int(E.height*k)),Image.LANCZOS);im.alpha_composite(E,(4*SS,int(30*SS-E.height/2)));d=ImageDraw.Draw(im);tl=t.replace(' 👇','');d.text((60*SS,43*SS),'| '+tl,font=font(R_,z*SS),fill=(14,14,16),anchor='ls')
    if tl!=t:
        E=Image.open('em/'+EMO['👇']+'.png').convert('RGBA');E=E.crop(E.getbbox());k=42*SS/E.height;E=E.resize((int(E.width*k),int(E.height*k)),Image.LANCZOS);im.alpha_composite(E,(int(60*SS+font(R_,z*SS).getlength('| '+tl)+22*SS),int(30*SS-E.height/2)))
    return im.resize((1000,60),Image.LANCZOS)
def bio(F,i,L,end,x0=136,y0=760,z=35):
    """заголовок гаснет и проявляется, строка выезжает снизу из-под маски"""
    for j,(a,ti,h,e,t) in enumerate(L):
        if i<a:continue
        s=once(('bl',e,t,z),lambda:spr(bline(e,t,z)));q=i-a-(8 if j==0 else 0);k=min(1,(q+1)/12);y=y0+j*round(46*z/35);dd=36*z/35*(1-k);dy=int(dd)
        if dy<58:
            rgb,al=s
            if dd-dy>.01:M_=np.float32([[1,0,0],[0,1,dd-dy]]);p_=cv2.warpAffine(rgb*al[...,None],M_,(al.shape[1],al.shape[0]));al=cv2.warpAffine(al,M_,(al.shape[1],al.shape[0]));rgb=p_/np.maximum(al,1e-3)[...,None]
            h_=al.shape[0];al=al[:h_-dy] if dy else al;rgb=rgb[:h_-dy] if dy else rgb;y1=y-h_//2+dy;F[y1:y1+al.shape[0],x0:x0+1000]=(F[y1:y1+al.shape[0],x0:x0+1000]*(1-al[:,:W-x0,None][:,:1000])+rgb[:,:W-x0]*al[:,:W-x0,None])[:, :1000]
        nx=L[j+1][0] if j+1<len(L) else 99999
        if ti<=i<nx:o=min(1,(i-ti+1)/6)*min(1,max(0,(nx-i)/6));T(F,h,676,58,BKT,op=o)
def white():return np.full((HH,W,3),253,np.float32)
def half():
    F=white();F[897:]=0;return F
def phone(F,im,cx,cy,w,op):
    h=round(w*SCH/SCW);a=np.asarray(im.resize((w,h),Image.LANCZOS),np.float32)[...,::-1];x,y=int(cx-w/2),int(cy-h/2);F[y:y+h,x:x+w]=F[y:y+h,x:x+w]*(1-op)+a*op
def refphones(F,k,low):
    x=cv2.imread('rp/%03d.png'%k);x=cv2.resize(x,(W,HH),interpolation=cv2.INTER_LANCZOS4).astype(np.float32);x=x+.55*(x-cv2.GaussianBlur(x,(0,0),1.3));F[:896]=x[:896]
    if low:F[1046:1684,384:696]=x[1046:1684,384:696]
    return F
RED=None
def red(i,a,b):
    """список сценариев: тёмный монитор, две колонки, ступенчатый след прокрутки"""
    global RED
    q=i-a;n=b-a
    if RED is None:
        rs=np.random.RandomState(3);g=np.load('plate.npy')+rs.normal(0,1.1,(HH,W))[...,None].astype(np.float32)   # его же комната: кадры без букв
        IT=json.load(open('list.json'));cw=520
        def col(items,bgc):
            hh=[];H=0
            for c_,t in items:
                ls=[];cur='';
                for w_ in (c_+' | '+t).split(' '):
                    if font(B_,31).getlength((cur+' '+w_).strip())>cw-112:ls.append(cur);cur=w_
                    else:cur=(cur+' '+w_).strip()
                ls.append(cur);hh.append(ls);H+=len(ls)*38+82
            im=Image.new('RGBA',(cw,H+60),bgc);d=ImageDraw.Draw(im);y=36
            CI={'Продажи':(96,150,220),'Опыт':(224,48,40),'Блог':(90,200,70),'Мышление':(236,236,236),'Система':(240,180,60)}
            for (c_,t),ls in zip(items,hh):
                k=CI[c_]
                if c_=='Опыт':d.ellipse((17,y+2,43,y+28),fill=k)
                elif c_=='Продажи':d.ellipse((23,y,37,y+14),fill=k);d.pieslice((17,y+15,43,y+41),180,360,fill=k)
                elif c_=='Мышление':
                    for u in range(4):d.rectangle((17,y+3+u*7,43 if u<3 else 34,y+6+u*7),fill=k)
                else:d.rounded_rectangle((18,y+3,42,y+27),5,fill=k)
                for j,l in enumerate(ls):d.text((62,y+26+j*38),l,font=font(B_,31),fill=(205,205,208),anchor='ls')
                y2=y+len(ls)*38;d.rounded_rectangle((20,y2+6,44,y2+26),5,outline=(140,140,145),width=3);d.text((56,y2+27),str(1+len(t)%3),font=font(R_,24),fill=(140,140,145),anchor='ls');y+=len(ls)*38+82
            return im
        A=col(IT,(8,8,10,0));B=col([('Опыт',t) for _,t in IT[20:27]],(74,58,10,120));RED=(g,spr(A),spr(B))
    g,A,B=RED;F=g.copy()
    def ypos(t):u=min(1,max(0,t/(n+4)));return (A[1].shape[0]-1700)*(.04*u+.96*(u**1.25*(1.9-.9*u**1.1)))
    vel=abs(ypos(q+.5)-ypos(q-.5));ns=1 if vel<5 else 4
    for spr_,x0,x1,w in((B,-250,-262,520),(A,330,300,520)):
        Ht=spr_[1].shape[0];R=0;AL=0
        for j in range(ns):
            y=ypos(q-(j/ns)*1.15+.3)
            if spr_ is B and y>Ht:continue
            M=cv2.getPerspectiveTransform(np.float32([[0,y],[w,y],[w,y+1800],[0,y+1800]]),np.float32([[x0+22,120],[x0+22+w*.80,120],[x1+w*.98,2010],[x1-12,2010]]))
            c0=max(0,int(y)-60);c1=min(Ht,int(y)+1900)
            if c1<=c0:continue
            M=M@np.float32([[1,0,0],[0,1,c0],[0,0,1]]);al=spr_[1][c0:c1];p=cv2.warpPerspective(spr_[0][c0:c1]*al[...,None],M,(W,HH),flags=cv2.INTER_LINEAR);R=R+p;AL=AL+cv2.warpPerspective(al,M,(W,HH))
        if np.isscalar(R):continue
        R=R/ns;AL=(AL/ns)[...,None];yy=np.arange(HH,dtype=np.float32);fd=(np.clip((yy-110)/260,0,1)*(.62+.38*np.clip(yy/1100,0,1)))[:,None,None];F=F*(1-AL*fd)+R*fd*(1.12 if spr_ is A else .66)
    k=np.exp(-((np.arange(HH)-SMY)/62.)**2)[:,None,None]*.40;F*=1-k*np.exp(-((np.arange(W)-540)/250.)**4)[None,:,None];return F
# ---------------- общее тело
def body(B,i):
    s=S
    if i<s['nach']:                                   # If i had — кадр стоит
        F,z=face(B,i,70,'n');cap(F,'a',W2,0,s['nach'],i,CY);return F
    if i<s['ya1']:                                    # start my instagram from scratch
        a=s['nach'];q=i-a;F=white();z0=at('нуля')-7;f=min(1,max(0,(i-z0)/5));g=min(1,max(0,(i-z0-5)/4))
        fo,fc,po=('7 824',1-f,'158') if f<1 else ('0',g,'0');prof(F,i,'sikalievv','Ахмед | маркетинг, ИИ, продажи',fo,a,op=min(1,max(0,(q-5)/8)),fc=fc,posts=po)
        cap(F,'b',W2,a,s['ya1'],i,1060 if q>=6 else SMY,70,BKT);return F
    if i<s['perv']:
        a=s['ya1'];q=i-a;F=white()
        if q<4:prof(F,i,'sikalievv','Ахмед | маркетинг, ИИ, продажи','0',a,op=.5*(1-q/4),posts='0')
        cap(F,'c',W2,a,s['perv'],i,938,128,BKT,grow=True);return F
    if i<s['nik']:
        a=s['perv'];q=i-a;F,z=face(B,i,q,'o');T(F,'1. Оформил бы профиль',CY+4,96,p=SER,cz=z,sh=12);cap(F,'d',W2,at('вот',1),s['nik'],i,CY+118,70,cz=z);return F
    if i<s['vop']:
        a=s['nik'];q=i-a;F=white();b0=aft('в',at('имя'));ch=at('чем');z1=at('зовут')
        n=max(0,min(1,(i-at('твое')+1)/(at('имя')-at('твое')+6)));nick='sikalievv'[:round(9*n)];nm='Ахмед | маркетинг, ИИ, продажи'
        k=round(5*max(0,min(1,(i-at('тебя')+4)/(z1-at('тебя')+6)))) if i<ch else 5+round((len(nm)-5)*max(0,min(1,(i-ch)/(at('занимаешься')-ch+10))))
        prof(F,i,nick,nm[:k],'0',a,sc=1+.045*q/(s['vop']-a),y=846,posts='0');cap(F,'e',W2,a,s['vop'],i,1066,54,BKT);return F
    if i<s['p1']:
        a=s['vop'];F,z=face(B,i,i-a,'o');t=at('три')-1
        if i<t:cap(F,'f',W2,a,t,i,CY,cz=z)
        else:T(F,'3 строчки',CY+4,152,p=SER,cz=z,sh=14,op={0:1,1:.35,2:.35,3:1}.get(i-t,1))
        return F
    if i<s['vt']:
        F=white();L=[(s['p1'],at('миссия')-4,'1. Миссия','🚀','Помогаю экспертам продавать через блог'),(s['p2'],at('результаты')-4,'2. Результаты','👀','2 млн $ продаж через блоги клиентов'),(s['p3'],at('написать')-4,'3. Что написать в директ','💰','Напиши «БЛОГ» в директ 👇')]
        bio(F,i,L,s['vt']);return F
    if i<s['kazh']:
        a=s['vt'];F,z=face(B,i,i-a,'o');cap(F,'g',W2,a,s['kazh'],i,CY,cz=z);return F
    if i<s['inst']:
        a=s['kazh'];q=i-a;F=np.zeros((HH,W,3),np.float32);cz=1+.165*(ZO[min(79,q)]-1)/.333
        if q>=1:cap(F,'h',W2,a,s['inst'],i,SMY,70,cz=cz)
        return F
    if i<s['povt']:                                   # телефоны — запись автора, кадр в кадр
        a=s['inst'];q=i-a;F=half();t=at('тик')-1-a;n=s['povt']-a;k=q if q<t else 24+(q-t)*(126-24)/(n-1-t);F=refphones(F,min(126,int(round(k))) if q>=t else min(23,q),q>=t)
        cap(F,'i',W2,a,s['povt'],i,SMY if q<t else 966,70);return F
    if i<s['potom']:
        a=s['povt'];F,z=face(B,i,i-a,'i')
        if i<at('пятьдесят')-1:cap(F,'j',W2,a,at('пятьдесят')-1,i,CY,cz=z)
        else:T(F,'50 роликов.' if i>=at('роликов') else '50',CY,70,cz=z)
        return F
    for k,nx,w in(('potom','form',1),('form','temy',0),('temy','pros',1),('pros','vse',0)):
        if i<s[nx]:F=white() if w else np.zeros((HH,W,3),np.float32);cap(F,'k'+k,W2,s[k],s[nx],i,SMY,70,BKT if w else WH,sh=0);return F
    if i<s['tret']:
        a=s['vse'];F,z=face(B,i,i-a,'i');cap(F,'l',W2,a,s['tret'],i,CY,cz=z,big={'изучил':138});return F
    if i<s['nap']:
        q=i-s['tret'];F=np.zeros((HH,W,3),np.float32);T(F,'Третье',1056,176,sh=0)
        if q>=8:T(F,'3',916,158,sh=0,x=536)
        return F
    if i<s['dob']:a=s['nap'];F=red(i,a,s['dob']);cap(F,'m',W2,a,s['dob'],i,SMY,70);return F
    if i<s['chet']:a=s['dob'];F,z=face(B,i,i-a,'o');cap(F,'n',W2,a,s['chet'],i,CY,cz=z,big={'свой':126,'опыт':138});return F
    if i<s['napsl']:
        a=s['chet'];q=i-a;F=white();t=at('самое')-1
        if i<t:
            T(F,'Четвёртое',962,172,BKT)
            if q>=9:T(F,'4',1090,150,BKT,x=536)
        else:cap(F,'o',W2,t,s['napsl'],i,938,128,BKT,grow=True)
        return F
    a=s['napsl'];b=at('блог')-1;r=[a,snp(at('она')),snp(at('что',1) if [f for x,f in W2 if x=='что' and f>b][:1]==[] else [f for x,f in W2 if x=='что' and f>b][0]-4),N];m=[k for k in range(3) if i>=r[k]][-1]
    q=i-r[m];F,z=face(B,i,q,('o','i','o')[m])
    if i<b:cap(F,'p',W2,a,b,i,CY,cz=z)
    else:T(F,'«БЛОГ»',CY+76,154,p=SER,cz=z,sh=14);cap(F,'q',W2,b+3,N,i,CY+202,66,cz=z)
    return F
# ---------------- хук 2: «Я не хвастаюсь» — Not to flex
# его ролики; просмотры — настоящие, из статистики Инстаграма на 02.01.2027 (показаны только у самых больших)
HG=[115,76,24,44,88,80,'th/nezrelost.png',96,28,61,65,84,109,68,110]
ui.VW.update({115:'1,2 млн','th/nezrelost.png':'134 тыс.',24:'74 тыс.',65:'29 тыс.',61:'16,5 тыс.',44:'14,8 тыс.',96:'13 тыс.'})
def hgrid():
    cw,ch=171,305;im=Image.new('RGBA',(cw*5,ch*3),(255,255,255,255));d=ImageDraw.Draw(im)
    for j,n in enumerate(HG):
        t=Image.open(F_[n] if isinstance(n,int) else n).convert('RGB').resize((cw,int(cw*16/9)+1),Image.LANCZOS).crop((0,0,cw,ch));x,y=(j%5)*cw,(j//5)*ch;im.paste(t,(x,y));v=VW.get(n)
        if v:
            g=Image.new('L',(cw,70),0);ImageDraw.Draw(g).rectangle((0,20,cw,70),fill=150);im.paste((0,0,0),(x,y+ch-70),g.filter(ImageFilter.GaussianBlur(14)));icon(d,'eye',x+24,y+ch-24,20,(255,255,255),3);tx(d,x+42,y+ch-14,v,24,(255,255,255),B_);w=42+font(B_,24).getlength(v)
            if n in VTOP:
                P=[(x+w/2+4+(w/2+12)*math.cos(t/20*6.5-2.2)*(1+.04*math.sin(t)),y+ch-24+(21+t*.18)*math.sin(t/20*6.5-2.2)) for t in range(21)];d.line(P,fill=(232,30,30),width=5,joint='curve')
    return im
VTOP={115,24,61,65,44,96,'th/nezrelost.png'}
def hook2(B,i):
    no=at('но',0,A2);vo=aft('я',at('хорош',0,A2),A2);vo=snp(vo,E2);bo=138
    if i<no:
        F,z=face(B,i,i,'o');k=max(0,1-i/12)**.8
        if k>0:g=(F@np.float32([.114,.587,.299]))[...,None];F=F*(1-k)+g*(.9)*k
        if i>=2 and i<at('хвастаюсь',0,A2):T(F,'Я не',CY,70,cz=z)
        elif i>=2:T(F,'хвастаюсь,',CY+6,150,cz=z)
        return F
    if i<vo:
        q=i-no;F=white();g=once('hg',lambda:spr(hgrid()));sc=.988*(1+.03*max(0,1-q/30));op=min(1,max(0,q)/7);put(F,g,540,980,sc,op)
        ho=at('очень',0,A2)-1;up=ease(q/30)*56;L=[('но',no,0),('в маркетинге,',at('маркетинге',0,A2),0),('в соцсетях',at('соцсетях',0,A2),0),('я',aft('я',at('соцсетях',0,A2),A2),0)]
        wd=[float(np.ptp(np.where(text2(t,58,BKT)[1].max(0)>.3)[0])) for t,_,_ in L];gp=24;x0=540-(sum(wd)+3*gp)/2;L2=[]
        for (t,f,_),w_ in zip(L,wd):L2.append((t,f,x0+w_/2));x0+=w_+gp
        L=L2
        for t,f,x in L:
            if i>=f-1:T(F,t,440-up-14,58,BKT,x=x,op=1)
        if i>=ho:T(F,'очень хорош',462-up+24,112,BKT,p=SER,op=min(1,(i-ho+1)/3),sh=0)
        return F
    if i<bo:F,z=face(B,i,i-vo,'i');cap(F,'h2b',A2,vo,bo,i,CY,cz=z,big={'8':138});return F
    q=i-bo;F,z=face(B,i,q,'o');cap(F,'h2c',A2,bo,H2N,i,CY,cz=z,big={'долларов':112,'миллионов':112,'2':150});return F
# ---------------- хук 1: айпад
def hook1(B,i):
    ch=snp(at('часть',0,A1),E1);r1=at('мои',0,A1);r2=snp(at('часть',1,A1),E1);r3=snp(at('кто',0,A1),E1);sc=snp(at('сейчас',1,A1)-3,E1);y=862
    if i<ch:
        F,z=face(B,i,i,'o',cy=422);k=max(0,1-i/12)**.8
        if k>0:g=(F@np.float32([.114,.587,.299]))[...,None];F=F*(1-k)+g*.9*k
        if i>=1:cap(F,'x1',A1,0,ch,i,y,cz=z,big={'минуту':118,'люди':118})
        return F
    if i<r1:
        F,z=face(B,i,i-ch,'i',cy=640,cx=540,amp=.5);cap(F,'x2',A1,ch,r1,i,y+6,cz=1.);return F
    if i<sc:
        F=white();L=[(r1-2,at('программы',0,A1)-4,'1. Программы','🎓','Часть хочет на мои программы'),(r2,at('консультации',0,A1)-4,'2. Консультации','💬','Часть хочет на мои консультации'),(r3,at('лично',0,A1)-4,'3. Лично со мной','🤝','Кто-то хочет работать лично')]
        bio(F,i,L,sc,x0=132,z=45);return F
    F,z=face(B,i,i-sc,'o',cy=422);cap(F,'x3',A1,sc,H1N,i,y,cz=z);return F
def render(out,fn,bn,a,b):
    B=Base(bn);w=writer(out)
    for i in range(a,b):w.stdin.write(np.clip(fn(B,i)+.5,0,255).astype(np.uint8).tobytes())
    w.stdin.close();w.wait();print(out,b-a,flush=True)
if __name__=='__main__':print(S,H1N,H2N);print(A1);print(A2);print(E1,E2)
