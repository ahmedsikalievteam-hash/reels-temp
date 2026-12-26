# e2 «Сильный личный бренд за 90 секунд» (реф. @calebralston). Координаты — масштаб 720, вывод 1080x1920.
import json,subprocess,sys,re,numpy as np,cv2,freetype as FT
S=1.5;W,H=1080,1920;FPS=30;SHIFT=80;SS=3
K=json.load(open('cuts.json'));WD=json.load(open('out_raw.json'))
FR=[f for a,b in K for f in range(a,b)];NF=len(FR);J=[int(x) for x in np.cumsum([b-a for a,b in K])[:-1]]
INTER,TT,OS="gf/Inter.ttf","gf/TikTok.ttf","gf/OpenSans.ttf"
# ---------- текст
def face(f,wg,size):
    F=FT.Face(f);ax=dict(wght=wg,opsz=32 if f==INTER else 36,wdth=100,slnt=0);F.set_var_design_coords([ax.get(a.tag,a.default) for a in F.get_variation_info().axes]);F.set_char_size(int(size*S*SS*64));return F
def runs(rs):   # [(текст,шрифт,вес,кегль,трек em)] -> маска SS, ширина; база на 0
    G=[];x=0
    for t,f,wg,size,tr in rs:
        F=face(f,wg,size)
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
def over(dst,col,a):   # предумноженное rgba поверх
    dst[...,:3]=dst[...,:3]*(1-a[...,None])+np.array(col,np.float32)*a[...,None];dst[...,3]=dst[...,3]*(1-a)+a
def sprite(rs,col,x,base,align='c',stroke=0,scol=(255,255,255),sh=((0,1.5,2.2,.85),)):
    m,w,P,up=runs(rs);a=dn(m);sp=np.zeros(a.shape+(4,),np.float32);sa=a
    if stroke:
        r=int(round(stroke*S*SS));sa=dn(cv2.dilate(m,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*r+1,2*r+1))))
    for dx,dy,bl,op in sh:
        q=cv2.GaussianBlur(sa,(0,0),bl*S);q=cv2.warpAffine(q,np.float32([[1,0,dx*S],[0,1,dy*S]]),(q.shape[1],q.shape[0]));over(sp,(0,0,0),np.clip(q*op*1.25,0,op))
    if stroke:over(sp,scol,sa)
    over(sp,col,a)
    X=x*S-(w*S/2 if align=='c' else 0)-P/SS;return sp,int(round(X)),int(round(base*S-(P+up)/SS)),w
def put(im,sp,x,y,al=1.):
    h,w=sp.shape[:2];x0,y0=max(0,x),max(0,y);x1,y1=min(W,x+w),min(H,y+h)
    if x1<=x0 or y1<=y0 or al<=0:return
    s=sp[y0-y:y1-y,x0-x:x1-x];r=im[y0:y1,x0:x1].astype(np.float32);im[y0:y1,x0:x1]=np.clip(r*(1-s[...,3:]*al)+s[...,:3]*al+.5,0,255).astype(np.uint8)
# ---------- время
ws=[w['w'] for w in WD]
def at(seq,k=0):
    q=seq.split();i=[i for i in range(len(ws)) if ws[i:i+len(q)]==q];assert len(i)>k,(seq,i);return WD[i[k]]['s']
def snap(t,r=.17):   # к ближайшей склейке
    j=min(J,key=lambda j:abs(j/30-t));return j/30 if abs(j/30-t)<=r else round(t*30)/30
# ---------- субтитры
import wave
_w=wave.open('voice.wav');_a=np.frombuffer(_w.readframes(_w.getnframes()),np.int16).astype(np.float32)/32768;_n=len(_a)//240
ENV=20*np.log10(np.sqrt((_a[:_n*240].reshape(_n,240)**2).mean(1))+1e-9)
CH="""построить|дико сильный|личный бренд|меньше чем|за 90 секунд=за девяносто секунд|я уже больше|8 лет продюсирую=восьми лет продюсирую|разных экспертов|самых топовых|бизнесменов|и расскажу|всё важное=все важное|из того что я знаю|первое|личный бренд|это когда ты|постоянно говоришь|о конкретных вещах|и показываешь их|через себя|и в какой-то момент=и в какой то момент|люди сами|начинают тебя|с ними связывать|вот это|и есть бренд|второе|хватит гнаться|за просмотрами|и вирусностью|ну перестаньте|стройте бренд|на доверии|доверие приводит|клиентов|а деньги|платят клиенты|а не просмотры|так очевидно|третье|найди|с чем ты|не согласен|вот что все|вокруг говорят|про жизнь|или про твою сферу|а ты считаешь|что это вообще|шляпа|четвёртое=четвертое|выбери|где ты реально|можешь побеждать|с тем|что у тебя|уже есть|то есть|не пытайся сразу|конкурировать|со всеми|найди направление|в котором|можешь стать|одним из лучших|и пятое|а по-хорошему=а по хорошему|это первое|пойми|чего ты|вообще хочешь|ответь на|4 вопроса=четыре вопроса|первое|зачем тебе бренд|второе|за что тебя|должны знать|чтобы ты этого|добился|третье|что тебе|для этого делать|и четвёртое=и четвертое|чему научиться|чтобы это делать|всё=все|а если|ты строишь|личный бренд|ради денег|то сначала пойми|на чём именно=на чем именно|ты будешь|зарабатывать|или если|у тебя мало продаж|и так далее|просто короче|напиши мне|слово «КАРТА»=слово карта|в комментарии|там внизу|я скину тебе|бесплатную|диагностику|её пройдёшь=ее пройдешь|и поймёшь=и поймешь|ключевые проблемы|и чё с ними делать=и че с ними делать""".split("|")
SUB=[];i=0
for c in CH:
    t,_,s=c.partition('=');s=(s or t).split();assert ws[i:i+len(s)]==s,(ws[i:i+len(s)],s);SUB.append([WD[i]['s'],WD[i+len(s)-1]['e'],t]);i+=len(s)
assert i==len(ws),(i,len(ws))
jj=[j/30 for j in J]
for k,c in enumerate(SUB):
    t=c[0];q=[j for j in jj if t-.35<j<=t+.06]
    if q or (k and t-SUB[k-1][1]>.2):   # после паузы — по началу голоса
        a=int((q[-1] if q else max(SUB[k-1][1],t-.12))*200)
        z=a
        while z<int((t+.25)*200) and not(ENV[z]>-55 and ENV[z:z+6].min()>-60):z+=1
        c[0]=max(q[-1] if q else 0,min(z/200,t+.08))
FS=[int(round(c[0]*30)) for c in SUB]+[NF]
HIDE={}   # фраза закончилась, склейка, до новой ≥0,25 с → погасить на склейке
for k in range(len(SUB)-1):
    j=[j for j in J if SUB[k][1]*30-2<=j<FS[k+1]]
    if j and FS[k+1]-j[0]>=8:HIDE[k]=j[0]
json.dump([{"t":round(f/30,3),"text":c[2]} for f,c in zip(FS,SUB)],open('subs.json','w'),ensure_ascii=False,indent=1)
SUBSH=((0,1,1.1,.8),(0,2,4.5,.8))
SUBY=379;TAIL=at('а если')-.02
SP=[sprite([(c[2],TT,500,43.5,-.018)],(255,255,255),360,SUBY if c[0]<TAIL else 338,sh=SUBSH) for c in SUB]
# ---------- заголовки
YEL=(30,192,253);TEAL=(112,110,44);RED=(47,38,200)
TI=[sprite([(t,INTER,900,sz,-.012)],col,360,b,sh=((0,2,2,.8),)) for t,sz,col,b in(("Как построить дико",48.7,YEL,172),("сильный личный бренд",48.7,YEL,217),("(за 90 секунд)",33,(255,255,255),253))]
def head(n,t):return sprite([(f"#{n}",INTER,900,58,-.03),(" - ",INTER,800,41,.03),(t,INTER,900,41,-.014)],TEAL,360,190,stroke=4,sh=((0,1,2.4,.33),))
T1=at("первое");T2=at("второе хватит");T3=at("третье найди");T4=at("четвертое выбери");T5=at("и пятое")+.2;TB=snap(at("ответь на"));TE=at("все а если")
HD=[(snap(T1),at("вот это"),head(1,"Говори о конкретном")),(snap(T2,.45),snap(T3,.45)-.03,head(2,"Доверие, а не просмотры")),(snap(T3,.45),snap(T4,.45)-.03,head(3,"Найди, с чем не согласен")),(snap(T4,.45),at("то есть не"),head(4,"Выбери, где победишь")),(T5,TB,head(5,"Пойми, чего хочешь"))]
print("ширины: титул",[round(s[3]) for s in TI],"рубрики",[round(h[2][3]) for h in HD],"субтитр макс",max((round(s[3]),c[2]) for s,c in zip(SP,SUB)))
def ramp(t,a,b,fi=.35,fo=.25):return max(0,min(1,(t-a)/fi,(b-t)/fo)) if a<=t<=b else 0
# ---------- вопросы
Q=[("1",(("Зачем тебе ",400),("бренд",750),("?",400)),at("зачем тебе")),("2",(("За что тебя должны ",400),("знать",750),("?",400)),at("за что тебя")),("3",(("Что для этого ",400),("делать",750),("?",400)),at("что тебе для")),("4",(("Чему ",400),("научиться",750),("?",400)),at("чему научиться"))]
def board(i,op):
    n,rs,_=Q[i];y=138+i*50;h=44;tx=61
    lab=sprite([(n+" -",TT,400,28.5,-.01)],(255,255,255),tx,y+32,'l',sh=());q=sprite([(t,TT,w,28.5,-.01) for t,w in rs],(255,255,255),tx+39,y+32,'l',sh=())
    w=39+q[3]+12+13
    sp=np.zeros((int((h+8)*S),int((w+8)*S),4),np.float32);m=np.zeros((sp.shape[0]*4,sp.shape[1]*4),np.uint8);r=int(5*S*4);a,b=int(4*S*4),int((4+w)*S*4);c,d=int(4*S*4),int((4+h)*S*4)
    cv2.rectangle(m,(a+r,c),(b-r,d),255,-1);cv2.rectangle(m,(a,c+r),(b,d-r),255,-1);[cv2.circle(m,(u,v),r,255,-1) for u in(a+r,b-r) for v in(c+r,d-r)]
    over(sp,RED,cv2.resize(m,(sp.shape[1],sp.shape[0]),interpolation=cv2.INTER_AREA).astype(np.float32)/255)
    ox,oy=int((50-4)*S),int((y-4)*S)
    if not op:x0=int((tx+38)*S)-ox;x1=int((50+w-11)*S)-ox;y0=int((y+6.5)*S)-oy;y1=int((y+h-6.5)*S)-oy;sp[y0:y1,x0:x1]=(255,255,255,1)
    for s in([lab,q] if op else [lab]):
        a=s[0];X,Y=s[1]-ox,s[2]-oy;h_,w_=sp.shape[:2];x0,y0=max(0,X),max(0,Y);x1,y1=min(w_,X+a.shape[1]),min(h_,Y+a.shape[0]);z=a[y0-Y:y1-Y,x0-X:x1-X];sp[y0:y1,x0:x1]=sp[y0:y1,x0:x1]*(1-z[...,3:])+z
    return sp,ox,oy,w
BD=[(board(i,0),board(i,1),Q[i][2]) for i in range(4)]
print("плашки до x=",[round(50+b[1][3]) for b in BD])
# ---------- картинки
def pic(f,x,y,w,h):
    im=cv2.resize(cv2.imread(f"img/{f}.png"),(int(w*S),int(h*S)),interpolation=cv2.INTER_AREA).astype(np.float32);sp=np.dstack([im,np.ones(im.shape[:2],np.float32)]);return sp,int(x*S),int(y*S)
CW,CHh=128,86;TC=at("где ты реально")-.05
CARDS=[(TC+.33*k,HD[3][1],pic(f"card{3-k}",36+k*(CW+7),222,CW,CHh)) for k in range(4)]
A,B=at("конкурировать"),at("найди направление");C,D=at("можешь стать"),at("и пятое")-.05
PICS=CARDS+[(A,B,pic("crowd",267,140,186,186)),(C,D,pic("man_a",140,140,186,186)),(C,D,pic("man_b",372,140,186,186))]
# ---------- таймер
TS=at("девяносто");TFLY=snap(at("я уже"));TEND=TE
def timer(im,t):
    if t<TS-.35 or t>TEND:return
    al=min(1,(t-TS+.35)/.5);e=np.clip((t-TFLY)/1.05,0,1);e=e*e*(3-2*e)
    cx=360+(634-360)*e;cy=222+(296-222)*e;r=78+(38-78)*e
    el=max(0,t-TS-.15);v=max(0,90-int(np.ceil(el)));col=(255,255,255)
    if v==60:
        p=el-29;k=min(1,p/.25);col=tuple(255*(1-k)+c*k for c in(95,225,200))
    Rr=int((r+14)*S);n=2*Rr;q=3;m=np.zeros((n*q,n*q),np.uint8);th=r*.15;ce=n*q//2
    fr=el/90*360   # убывает по часовой от 12
    ro=int(r*S*q);cv2.ellipse(m,(ce,ce),(ro,ro),-90,max(fr,2 if el>0 else 0),360,255,-1);cv2.circle(m,(ce,ce),int((r-th)*S*q),0,-1)
    F=FT.Face(OS);F.set_var_design_coords([dict(wdth=100,wght=680).get(a.tag,a.default) for a in F.get_variation_info().axes]);F.set_char_size(int(r*.97*S*q*64));G=[];x=0
    for c in str(v):
        F.load_char(c,FT.FT_LOAD_NO_HINTING|FT.FT_LOAD_RENDER);b=F.glyph.bitmap;G.append((np.array(b.buffer,np.uint8).reshape(b.rows,b.pitch)[:,:b.width].copy(),x+F.glyph.bitmap_left,F.glyph.bitmap_top));x+=F.glyph.advance.x/64
    F.load_char("0",FT.FT_LOAD_NO_HINTING);ph=F.glyph.outline.get_bbox().yMax/64
    for a,gx,gt in G:
        X=int(ce-x/2+gx);Y=int(ce+ph/2-gt);m[Y:Y+a.shape[0],X:X+a.shape[1]]=np.maximum(m[Y:Y+a.shape[0],X:X+a.shape[1]],a)
    a=cv2.resize(m,(n,n),interpolation=cv2.INTER_AREA).astype(np.float32)/255;sp=np.zeros((n,n,4),np.float32)
    s=cv2.warpAffine(cv2.GaussianBlur(a,(0,0),2.4*S*(.6+.4*r/78)),np.float32([[1,0,1.5*S],[0,1,2*S]]),(n,n));s2=cv2.GaussianBlur(a,(0,0),1.1*S);over(sp,(0,0,0),np.clip(np.maximum(s*1.25,s2*.7),0,.85));over(sp,col,a);put(im,sp,int(cx*S)-Rr,int(cy*S)-Rr,al)
# ---------- кадр: сдвиг вниз на SHIFT (стена сверху растянута), наезд 1,17
Z=1.17;AX,AY=372,415
ZS=[("меньше чем","я уже"),("и показываешь","и в какой"),("вот это и","второе хватит"),("стройте бренд","а деньги"),("а не просмотры","третье найди"),("с чем ты","вот что все"),("а ты считаешь","четвертое выбери"),("не пытайся","в котором можешь"),("а по хорошему","пойми чего"),("чтобы ты этого","третье что"),("то сначала","или если"),("напиши мне","я скину"),("и поймешь",None)]
ZM=[(int(round(snap(at(a),.45)*30)),int(round(snap(at(b),.45)*30)) if b else NF) for a,b in ZS]
def maps(z):
    y,x=np.mgrid[0:H,0:W].astype(np.float32);x=(x+.5)/S;y=(y+.5)/S;x=AX+(x-AX)/z;y=AY+(y-AY)/z
    sy=np.where(y<240,y*160/240,y-SHIFT);return cv2.convertMaps((x-.5).astype(np.float32),(sy-.5).astype(np.float32),cv2.CV_32FC1)
MP={1:maps(1),0:maps(Z)}
# верх стены в тень (правила v1.23/v1.25): белая графика читается, лицо не темнеет
_y,_x=np.mgrid[0:H,0:W].astype(np.float32)/np.float32(S)
_u=np.clip((_y-330)/(900-330),0,1);_s=(_u**3*(_u*(6*_u-15)+10))[...,None];_k=(.36+.07*np.clip(_y/330,0,1))[...,None]
_c=np.float32((1.0,1.0,1.0));DARK=(_k+(1-_k)*_s)*_c
_e=np.sqrt(((_x-362)/205)**2+((_y-770)/300)**2);_e=np.clip((1.12-_e)/.24,0,1);_e=(_e*_e*(3-2*_e))[...,None]   # лицо светлое, граница на чёрном капюшоне
DARK=DARK+(1-DARK)*_e;DH=int(900*S);DITH=np.random.default_rng(1).uniform(0,1,(DH,W,1)).astype(np.float32)
def frame(img,n):
    t=n/30;z=any(a<=n<b for a,b in ZM);m=MP[0 if z else 1];im=cv2.remap(img,m[0],m[1],cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
    im[:DH]=(im[:DH]*DARK[:DH]+DITH).clip(0,255).astype(np.uint8)
    a=min(1,(at_title_end-t)/.28)
    if a>0:[put(im,s[0],s[1],s[2],a) for s in TI]
    for x,y,s in HD:put(im,s[0],s[1],s[2],ramp(t,x,y))
    for x,y,s in PICS:
        if x<=t<y:put(im,*s)
    for c,o,q in BD:
        s=o if t>=q else c;put(im,s[0],s[1],s[2],ramp(t,TB,TE+.1,.2,.25))
    timer(im,t)
    k=max([i for i in range(len(SUB)) if FS[i]<=n],default=None)
    if k is not None and not(k in HIDE and n>=HIDE[k]):put(im,*SP[k][:3])
    return im
at_title_end=at("меньше чем")+.05
if __name__=="__main__":
    c=cv2.VideoCapture('src.mp4')
    if sys.argv[1]=="--still":
        for t in map(float,sys.argv[2].split(",")):
            n=int(round(t*30));c.set(cv2.CAP_PROP_POS_FRAMES,FR[n]);cv2.imwrite(f"still_{t}.png",frame(c.read()[1],n))
        sys.exit()
    a,b=int(sys.argv[2]),min(NF,int(sys.argv[3]));c.set(cv2.CAP_PROP_POS_FRAMES,FR[a]);pos=FR[a]-1;last=None
    e=subprocess.Popen(f"ffmpeg -v error -y -f rawvideo -pix_fmt bgr24 -s {W}x{H} -r 30 -i - -vf scale=out_color_matrix=bt709:out_range=tv -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:v libx264 -threads 1 -bsf:v h264_metadata=colour_primaries=1:transfer_characteristics=1:matrix_coefficients=1 -crf 18 -preset veryfast -pix_fmt yuv420p".split()+[sys.argv[1]],stdin=subprocess.PIPE)
    for n in range(a,b):
        while pos<FR[n]:
            ok,im=c.read();pos+=1
            if ok:last=im
        e.stdin.write(frame(last,n).tobytes())
    e.stdin.close();e.wait();print("ok",a,b)
