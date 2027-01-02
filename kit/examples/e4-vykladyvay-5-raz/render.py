# e4 «Выкладывай всё по 5 раз» (реф. @martinwang.mp4). Координаты — масштаб 720, вывод 1080x1920.
import json,subprocess,sys,numpy as np,cv2,freetype as FT
S=1.5;W,H=1080,1920;SS=3
K=json.load(open('cuts.json'));WD=json.load(open('v.json'));NO={int(k):v for k,v in json.load(open('nose.json')).items()}
FR=[f for k in K for f in range(k['a'],k['b'])];NF=len(FR);ED=[0]+[int(x) for x in np.cumsum([k['b']-k['a'] for k in K])];ST=[ED[i] for i in range(len(K))]
SC={}
for k,s in zip(K,ST):SC.setdefault(k['sc'],s/30)
SC['end']=NF/30
IN,TT="gf/Inter.ttf","gf/TikTok.ttf"
# ---------- текст
def face(f,ax,size):
    F=FT.Face(f);F.set_var_design_coords([ax.get(a.tag,a.default) for a in F.get_variation_info().axes]);F.set_char_size(int(size*S*SS*64));return F
def runs(t,f,ax,size,tr):
    G=[];x=0;F=face(f,ax,size)
    for ch in t:
        F.load_char(ch,FT.FT_LOAD_NO_HINTING|FT.FT_LOAD_NO_BITMAP|FT.FT_LOAD_RENDER);b=F.glyph.bitmap
        if b.rows:G.append((np.array(b.buffer,np.uint8).reshape(b.rows,b.pitch)[:,:b.width].copy(),x+F.glyph.bitmap_left,F.glyph.bitmap_top))
        x+=F.glyph.advance.x/64+tr*size*S*SS
    x0=min(g[1] for g in G);x1=max(g[1]+g[0].shape[1] for g in G);up=max(g[2] for g in G);dn=max(g[0].shape[0]-g[2] for g in G)
    P=int(26*S*SS)//SS*SS;w=int(np.ceil((x1-x0+2*P)/SS))*SS;h=int(np.ceil((up+dn+2*P)/SS))*SS;m=np.zeros((h,w),np.uint8)
    for a,gx,gt in G:
        X=int(round(gx-x0))+P;Y=P+up-gt;m[Y:Y+a.shape[0],X:X+a.shape[1]]=np.maximum(m[Y:Y+a.shape[0],X:X+a.shape[1]],a)
    return m,(x1-x0)/S/SS,P,up
def dn(m):return cv2.resize(m,(m.shape[1]//SS,m.shape[0]//SS),interpolation=cv2.INTER_AREA).astype(np.float32)/255
def over(d,col,a):d[...,:3]=d[...,:3]*(1-a[...,None])+np.array(col,np.float32)*a[...,None];d[...,3]=d[...,3]*(1-a)+a
def sprite(t,f,ax,size,tr,x,base,align='c',col=(255,255,255),stroke=0,sh=()):
    m,w,P,up=runs(t,f,ax,size,tr);a=dn(m);sp=np.zeros(a.shape+(4,),np.float32);sa=a
    if stroke:
        r=int(round(stroke*S*SS));sa=dn(cv2.dilate(m,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*r+1,2*r+1))))
    for dx,dy,bl,op in sh:
        q=cv2.GaussianBlur(sa,(0,0),bl*S);q=cv2.warpAffine(q,np.float32([[1,0,dx*S],[0,1,dy*S]]),(q.shape[1],q.shape[0]));over(sp,(0,0,0),np.clip(q*op*1.3,0,op))
    if stroke:over(sp,(0,0,0),sa)
    over(sp,col,a);X=x*S-(w*S/2 if align=='c' else 0)-P/SS
    return sp,int(round(X)),int(round(base*S-(P+up)/SS)),w
def put(im,sp,x,y,al=1.):
    h,w=sp.shape[:2];x0,y0=max(0,x),max(0,y);x1,y1=min(W,x+w),min(H,y+h)
    if x1<=x0 or y1<=y0 or al<=0:return
    s=sp[y0-y:y1-y,x0-x:x1-x];r=im[y0:y1,x0:x1].astype(np.float32);im[y0:y1,x0:x1]=np.clip(r*(1-s[...,3:]*al)+s[...,:3]*al+.5,0,255).astype(np.uint8)
# ---------- время
ws=[w['w'] for w in WD]
def at(seq,k=0,d=.05):
    q=seq.split();i=[i for i in range(len(ws)) if ws[i:i+len(q)]==q];assert len(i)>k,(seq,i);return WD[i[k]]['s']+d
def snap(t,r=.2):
    j=min(ST,key=lambda j:abs(j/30-t));return j/30 if abs(j/30-t)<=r else round(t*30)/30
# ---------- хук и «ГАЗ»: крупные буквы с чёрной обводкой
I8=dict(wght=800,opsz=20);I6=dict(wght=640,opsz=20);SHH=((0,2,3,.35),)
def big(t,size,base,st=5,tr=.01):return sprite(t,IN,I8,size,tr,360,base,stroke=st,sh=SHH)
BIG=[(big("ВЫКЛАДЫВАЙ",72,186),0,SC['grow']),(big("ВСЁ ПО",62,272),at("все по"),SC['grow']),(big("5 РАЗ",192,958,5.5),at("пять раз"),SC['grow']),
     (big("НАПИШИ",80,190),snap(at("напиши мне")),snap(at("я скину"))),(big("В КОММЕНТАРИЯХ",45,250,4),at("газ в"),snap(at("я скину"))),(big("ГАЗ",236,975,5.5),at("газ в"),snap(at("я скину")))]
# ---------- список
LX=92;LH=[("1. Пробный рилс",SC['n1']),("2. Основная лента",SC['n2']),("3. Зум 1,05x → пробный",SC['n3']),("4. Новый заголовок → пробный",SC['n4']),("5. Снова в ленту (+90 дней)",SC['n5'])]
LY0,LP,LF=155,42.7,34;L_END=SC['tricks']
HEAD=sprite("Вот порядок:",IN,I8,38,.012,LX+17,113,'l',stroke=3.2,sh=((0,1,2,.3),))
LIST=[(sprite(t,IN,I6,LF,.012,LX,LY0+i*LP,'l',stroke=2.8,sh=((0,1,2,.3),)),snap(s)) for i,(t,s) in enumerate(LH)]
P4=sprite(LH[3][0],IN,I6,LF,.012,LX,LY0+3*LP,'l',col=(12,12,14));print("ширины списка",[round(s[0][3]) for s in LIST],HEAD[3],"хук",[round(b[0][3]) for b in BIG])
PILL=(at("только в белой"),SC['n5'])
def pill(im):
    x0,y0,w,h=[int(v*S*4) for v in(LX-12,LY0+3*LP-32,P4[3]+24,42)];q=np.zeros((h+32,w+32),np.uint8);r=int(7*S*4);o=16
    cv2.rectangle(q,(o+r,o),(o+w-r,o+h),255,-1);cv2.rectangle(q,(o,o+r),(o+w,o+h-r),255,-1)
    for a,b in((o+r,o+r),(o+w-r,o+r),(o+r,o+h-r),(o+w-r,o+h-r)):cv2.circle(q,(a,b),r,255,-1)
    q=cv2.resize(q[:q.shape[0]//4*4,:q.shape[1]//4*4],None,fx=.25,fy=.25,interpolation=cv2.INTER_AREA).astype(np.float32)/255;sp=np.zeros(q.shape+(4,),np.float32);over(sp,(255,255,255),q);put(im,sp,x0//4-4,y0//4-4)
# ---------- слова по одному
FIX={"все":"всё","лета":"лента","еще":"ещё","один":"один","пять":"5","девяносто":"90","четыре":"4","ста":"до 105%","инстаграм":"Инстаграм","инстаграма":"Инстаграма","кока":"Кока-Кола","то есть":"то есть","газ":"«ГАЗ»","пробный":"пробный","три":"3","два":"2"}
CAPF={SC[s] for s in SC}
SUB=[];i=[i for i in range(len(ws)) if WD[i]['s']>=SC['grow']-.08][0]
while i<len(WD):
    t,w=WD[i]['s'],ws[i];nx=ws[i+1] if i+1<len(ws) else ""
    if w=="до" and nx=="ста":w="до 105%";i+=3
    elif w=="кока":w="Кока-Кола";i+=1
    elif w=="кому" and nx=="то":w="кому-то";i+=1
    elif w=="то" and nx=="есть":w="то есть";i+=1
    elif w=="и" and nx=="номер":w="и номер 5";i+=2
    elif w=="номер":w="номер "+{"один":"1","два":"2","три":"3","четыре":"4","пять":"5"}[nx];i+=1
    else:
        w=FIX.get(w,w)
        while i+1<len(ws) and ws[i] in("в","с","на","не","и","а","об","по","я","у") and WD[i+1]['s']-t<.5:
            i+=1;q=FIX.get(ws[i],ws[i]);w+=" "+q
    SUB.append([t+.05,WD[i]['e']+.05,w,i]);i+=1
starts=[SC[s] for s in("grow","list","n1","n2","n3","n4","n5","tricks","free","five","sick","seen","proof","liked","cola","save","cta1")]+[at("напиши мне")]
for s in starts:
    q=min(SUB,key=lambda c:abs(c[0]-s));q[2]=q[2][0].upper()+q[2][1:] if q[2][0]!="«" else q[2]
FS=[int(round(c[0]*30)) for c in SUB]+[NF]
for k in range(len(SUB)):
    j=min(ST,key=lambda j:abs(j-FS[k]))
    if -2<=FS[k]-j<=5:FS[k]=j
for k in range(1,len(SUB)):FS[k]=max(FS[k],FS[k-1]+3)
OUT=[min(FS[k+1],int(round(SUB[k][1]*30))+10) for k in range(len(SUB))]
CY=886;SHC=((0,1.5,2.2,.6),(0,2,7,.5))
SP=[sprite(c[2],TT,dict(wght=600,opsz=20,wdth=96),43,-.015,360,CY,sh=SHC) for c in SUB];HIDE=[(BIG[3][1],BIG[3][2])]
print(len(SUB),"|".join(c[2] for c in SUB),"макс",max(s[3] for s in SP));json.dump([dict(t=f/30,text=c[2]) for f,c in zip(FS,SUB)],open("subs.json","w"),ensure_ascii=False)
# ---------- вставки: прямоугольники с размерами автора, за головой
rd=cv2.imread
def fit(im,w,h,cy=.5):
    k=max(w*S/im.shape[1],h*S/im.shape[0]);im=cv2.resize(im,None,fx=k,fy=k,interpolation=cv2.INTER_AREA if k<1 else cv2.INTER_CUBIC);w,h=round(w*S),round(h*S);y=int((im.shape[0]-h)*cy);x=(im.shape[1]-w)//2;return im[y:y+h,x:x+w]
GEO=np.load("as/geo.npy");FRM=np.load("as/frame.npy");SCR=np.load("as/scroll.npy")
SC["_g"]=0
def grid(t):
    p=t-SC['_g'];x0,g0,g1=GEO;M=SCR.shape[0]-(g1-g0)-2;v=0
    q=np.clip((p-.95)/1.0,0,1);y=418*(q*q*(3-2*q)*.35+(1-(1-q)**3)*.65)+10*np.clip((p-1.9)/.9,0,1);n=int(y);f=FRM.copy();A=SCR[n:n+g1-g0].astype(np.float32);B=SCR[n+1:n+1+g1-g0].astype(np.float32);f[g0:g1,x0:x0+SCR.shape[1]]=(A+(B-A)*(y-n)+.5).astype(np.uint8);return f
_v=cv2.VideoCapture('pinvid/v9.mp4');_v.set(1,746);BEAR=[]
for _ in range(150):
    ok,f=_v.read()
    if not ok:break
    BEAR.append(fit(f[302:572,164:558],320,206))
def bear(t):return BEAR[min(len(BEAR)-1,int((t-SC['cola'])*30*.8))]
_ff=[i for i,k in enumerate(K) if k['sc']=='free'];SC['_f']=ST[_ff[-1]]/30;SC['_g']=snap(at("просто потому"),.25)
eyes=rd("pin/c_2.png");eyes=eyes[:,:]
kv=[cv2.resize(rd(f"kon/k{i}-01.jpg"),(round(x*S),round(x*S*1.5)),interpolation=cv2.INTER_AREA) for i,x in((1,120),(2,120),(3,120),(4,120),(5,196))]
def fan():
    w,h=(4*116+3*10),174;c=np.zeros((round(h*S),round(w*S),4),np.float32)
    for j,i in enumerate((0,1,2,3)):
        q=cv2.resize(kv[i],(round(116*S),round(174*S)),interpolation=cv2.INTER_AREA);x=round(j*126*S);c[:q.shape[0],x:x+q.shape[1],:3]=q;c[:q.shape[0],x:x+q.shape[1],3]=1
    return c
FAN=fan();t_k=snap(at("я сделал конспект"));t_n=snap(at("напиши мне"));t_s=snap(at("я скину"))
CARD,STRIP,PREV=rd("as/card_.png"),rd("as/strip_.png"),rd("as/prev_.png");PREV=cv2.resize(PREV,(round(204*S),round(363*S)),interpolation=cv2.INTER_AREA)
SHN=fit(rd("pin/a_6.png"),290,290);BOY=fit(rd("pin/b_5.png"),264,206);EY=fit(eyes,204,203)
def row(names,h,gap=12,asp=391/637,pad=0):   # ряд роликов одной высоты с прозрачными просветами
    T=[rd(n) for n in names];w=h*asp;W_=round((len(T)*w+(len(T)-1)*gap)*S);c=np.zeros((round(h*S),W_,4),np.float32)
    for i,t in enumerate(T):
        q=fit(t,w,h,1.);x=round(i*(w+gap)*S);q=q[:,:W_-x];c[:q.shape[0],x:x+q.shape[1],:3]=q;c[:q.shape[0],x:x+q.shape[1],3]=1
    return c
def mid(p):return 360-p.shape[1]/S/2
def png(f,w):   # карточка из браузера с прозрачностью
    q=cv2.imread(f,-1).astype(np.float32);k=w*S/q.shape[1];n=(round(w*S),round(q.shape[0]*k))
    if q.shape[2]==3:return cv2.resize(q,n,interpolation=cv2.INTER_AREA)
    q[...,:3]*=q[...,3:]/255;q=cv2.resize(q,n,interpolation=cv2.INTER_AREA);q[...,3]/=255;q[...,:3]/=np.maximum(q[...,3:],.02);return np.clip(q,0,255)
R1,R2,LIKE,ACT1,ACT2=png("as/para.png",388),png("as/tri.png",444),png("as/like.png",384),png("as/act1.png",440),png("as/act2.png",440)
KN=row(["kon5/c-01.jpg","kon5/s-04.jpg","kon5/s-05.jpg"],184,12,2/3)
ST3=cv2.resize(rd("as/strip3.png"),(round(520*S),round(118*S)),interpolation=cv2.INTER_AREA)
_q=cv2.imread("as/vopros.png",-1).astype(np.float32);_q[...,:3]*=_q[...,3:]/255;_q=cv2.resize(_q,(round(440*S),round(212*S)),interpolation=cv2.INTER_AREA);_q[...,3]/=255;_q[...,:3]/=np.maximum(_q[...,3:],.02);QST=np.clip(_q,0,255)
# (картинка или функция, x, y, начало, конец)
INS=[(CARD,180,88,2.4,SC['_g']),(grid,200,84,SC['_g'],SC['list']),(R1,mid(R1),88,SC['free']+(ED[[k['sc'] for k in K].index('free')+1]-ED[[k['sc'] for k in K].index('free')])/30,SC["_f"]),
 (QST,140,104,SC['sick'],SC['seen']),(R2,mid(R2),88,SC['proof'],at("просмотры лайки")),(ST3,100,186,at("просмотры лайки"),SC['liked']),
 (LIKE,mid(LIKE),84,at("им понравилось"),snap(at("а если им"))),(bear,200,84,SC['cola'],SC['save']),(ACT1,mid(ACT1),84,SC['save'],snap(at("отправь себе"))),(ACT2,mid(ACT2),84,snap(at("отправь себе")),SC['cta1']),(KN,mid(KN),84,t_k,t_n),(FAN,113,87,t_s,SC['end'])]
INS=[(a,x,y,round(s*30),round(e*30)) for a,x,y,s,e in INS]
if __name__=="__main__" and len(sys.argv)>1 and sys.argv[1]=="info":print([(round(s/30,2),round(e/30,2)) for *_,s,e in INS])
# ---------- камера: крупность сцен как у автора × 1,06 запас
B0=1.06;ZS=dict(hook=None,grow=1,list=1,n1=1,n2=1,n3=1.05,n4=1,n5=1,tricks=1.1,free=1.1,five=1,sick=1.1,seen=1.1,proof=None,liked=1,cola=1.1,save=1,cta1=1.06,cta2=1.12,cta3=1)
def zoom(n,sc):
    t=n/30
    if sc=="hook":return B0*(1+.09*min(1,t/SC['grow']))
    if sc=="proof":return B0*(1.008+.066*(t-SC['proof'])/(SC['liked']-SC['proof']))
    return B0*ZS[sc]
SCN=[k['sc'] for k in K for _ in range(k['b']-k['a'])];Z=np.array([zoom(n,SCN[n]) for n in range(NF)])
def TX(sc,z):return 404 if False else 360
def TY(z,sc=""):return 560*z-(25 if sc=="cta2" else 0)
nz=np.array([NO[f][:2] for f in FR]);OX=np.zeros(NF);OY=np.zeros(NF)
for a,b in zip(ED,ED[1:]):
    q=nz[a:b];n=b-a;g=np.arange(n);s=np.zeros_like(q)
    for i in range(n):
        e=min(i,n-1-i);sg=3+min(e,24)*.75;w=np.exp(-.5*((g-i)/sg)**2);s[i]=(q*w[:,None]).sum(0)/w.sum()
    for i in range(n):
        m=a+i;OX[m]=Z[m]*s[i,0]-TX(SCN[m],Z[m]);OY[m]=Z[m]*s[i,1]-TY(Z[m],SCN[m])
OX=np.clip(OX,0,(Z-1)*720);OY=np.clip(OY,0,(Z-1)*1280)
FX,FY=Z*nz[:,0]-OX,Z*nz[:,1]-OY
if len(sys.argv)>1 and sys.argv[1]=="info":
    for j in ST[1:]:
        d=(FX[j]-FX[j-1],FY[j]-FY[j-1]);print(f"{j/30:.2f} {SCN[j]} скачок {d[0]:.0f},{d[1]:.0f}",end="; ")
    print("\nнос x",FX.min(),FX.max(),"y",FY.min(),FY.max());sys.exit()
def maps(z,ox,oy,sx):
    y,x=np.mgrid[0:H,0:W].astype(np.float32);return (((x+.5)/S+ox)/z*sx-.5).astype(np.float32),(((y+.5)/S+oy)/z*sx-.5).astype(np.float32)
_y,_x=np.mgrid[0:H,0:W].astype(np.float32);VG=1-.10*np.clip((((_x-540)/760)**2+((_y-900)/1250)**2),0,1)[...,None]**1.5
LUT=np.array([255*(lambda u:u+.03*np.sin((u-.5)*2*np.pi)*(1 if u<.5 else .7))(i/255) for i in range(256)]);LUT=np.clip(LUT,0,255)
WB=np.float32([1.035,1.0,.985])
rng=np.random.default_rng(4);GR=[rng.normal(0,.8,(H//2,W//2,1)).astype(np.float32) for _ in range(6)]
def frame(n):
    src=cv2.imread(f"frh2/{FR[n]}.jpg");sc=SCN[n];mx,my=maps(Z[n],OX[n],OY[n],1.75);im=cv2.remap(src,mx,my,cv2.INTER_LANCZOS4,borderMode=cv2.BORDER_REPLICATE).astype(np.float32)
    im+=.15*(im-cv2.GaussianBlur(im,(0,0),1.3));im=np.clip(im*WB,0,255);im=LUT[im.astype(np.uint8)].astype(np.float32)*VG
    for a,x,y,s,e in INS:
        if s<=n<e:
            p=a(n/30) if callable(a) else a;X,Y=round(x*S),round(y*S);h,w=p.shape[:2];R=im[Y:Y+h,X:X+w]
            al=cv2.imread(f"mth2/{FR[n]}.png",0);al=cv2.imread(f"mth2/{FR[n]-1}.png",0) if al is None else al;q=cv2.remap(al,((mx[Y:Y+h,X:X+w]+.5)/1.75-.5),((my[Y:Y+h,X:X+w]+.5)/1.75-.5),cv2.INTER_LINEAR).astype(np.float32)/255;q=np.clip((q-.34)/.6,0,1)[...,None]
            bgc=np.median(im[20:120,200:900].reshape(-1,3),0);F=np.clip((R-(1-q)*bgc)/np.maximum(q,.3),0,255);F=np.minimum(F,R+8)
            if p.shape[2]==4:ia=p[...,3:];im[Y:Y+h,X:X+w]=(p[...,:3]*(1-q)+F*q)*ia+R*(1-ia)
            else:im[Y:Y+h,X:X+w]=p*(1-q)+F*q
    im=np.clip(im+cv2.resize(GR[n%6],(W,H))[...,None]+.5,0,255).astype(np.uint8);t=n/30+1e-4
    if SC['list']<=t<L_END:
        put(im,*HEAD[:3])
        for i,(s,t0) in enumerate(LIST):
            if t>=t0:
                if i==3 and PILL[0]<=t<PILL[1]:pill(im);put(im,*P4[:3])
                else:put(im,*s[:3])
    for s,a,b in BIG:
        if a<=t<b:put(im,*s[:3])
    if not any(a<=t<b for a,b in HIDE):
        for k in range(len(SUB)):
            if FS[k]<=n<OUT[k]:put(im,*SP[k][:3])
    return im
if __name__=="__main__":
    if sys.argv[1]=="still":
        for v in sys.argv[2:]:cv2.imwrite(f"s_{v}.jpg",frame(int(float(v)*30)),[1,92])
        sys.exit()
    o,a,b=sys.argv[1],int(sys.argv[2]),min(NF,int(sys.argv[3]));p=subprocess.Popen(f"ffmpeg -v error -y -f rawvideo -pix_fmt bgr24 -s {W}x{H} -r 30 -i - -vf scale=out_color_matrix=bt709:out_range=tv,format=yuv420p -c:v libx264 -preset medium -crf 19 -g 30 -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv {o}".split(),stdin=subprocess.PIPE)
    for n in range(a,b):p.stdin.write(frame(n).tobytes())
    p.stdin.close();p.wait();print("готово",a,b)
