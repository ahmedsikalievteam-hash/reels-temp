import json,subprocess as sp,numpy as np,cv2,sys,os,re
from PIL import Image,ImageDraw,ImageFont
W,H,SR,S,Q=1080,1920,48000,1.5,3
f30=lambda t:int(round(t*30));SRC='src.mp4'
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
IT=['Скриншоты в воздухе','Россыпь фоток','Рваный коллаж','Киношный минимализм','Чёрно-белый скетч','Взрыв','Кадр за рулём','Разворот журнала','Иконки вразброс','Предмет + стрелка','Текст над головой','Кадр сбоку']
IS=[out(t) for t in(14.37,21.3,24.57,36.3,39.37,51.3,66.57,70.7,74.83,78.93,87.57,89.27)];SAVE=out(92.77);CTA=out(107.3)
T0=['hack','sketch','car','fraud','icons','spread'];CS=[(round(q*IS[0]/len(T0)),n) for q,n in enumerate(T0)]
CS+=[(IS[0],'float'),(IS[1],'dump'),(IS[2],'ripped2'),(IS[3],'cine'),(IS[4],'sketch'),(IS[5],'hack'),(out(60.33),'million'),(IS[6],'car'),(IS[7],'spread'),(IS[8],'icons'),(IS[9],'poison'),(out(83.0),'fraud'),(IS[10],'bots'),(IS[11],'side')]
CC={n:card(n) for _,n in CS};print('обложки',[(round(k/30,2),n) for k,n in CS],'сохрани',SAVE/30,'призыв',CTA/30)
# ---------- текст ----------
def ink(txt,f,x,y,anchor,w=W,h=int(360*S)):
    im=Image.new('L',(w*Q,h*Q));ImageDraw.Draw(im).text((x*S*Q,y*S*Q),txt,font=f,fill=255,anchor=anchor);return np.asarray(im.resize((w,h),Image.BOX)).astype(np.float32)/255
TITLE='12 обложек, которые нужны тебе в 2027';z=40.
while INT(z*S*Q,650).getlength(TITLE)/S/Q>568:z-=.1
ZT=z;ZI=22.4;Y0,PI=167.,29.6;NX,TX=(96,432),(105,441)
wl=[INT(ZI*S*Q,600,20).getlength(t)/S/Q for t in IT];print('заголовок',round(ZT,1),'пункты',ZI,'ширины',[round(w) for w in wl],'края',78,round(max(TX[1]+w for w in wl[6:])))
BASE=ink(TITLE,INT(ZT*S*Q,650),360,114,'mm')
for q in range(12):BASE=np.maximum(BASE,ink(f'{q+1}.',INT(ZI*S*Q,600,20),NX[q//6],Y0+PI*(q%6),'rm'))
ITM=[ink(t,INT(ZI*S*Q,600,20),TX[q//6],Y0+PI*(q%6),'lm') for q,t in enumerate(IT)]
XR=[(np.where(m.max(0)>.02)[0][[0,-1]]) for m in ITM]
ORG=np.array((62,160,255),np.float32);WHT=np.array((255,255,255),np.float32)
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
    w,h,q=MW,MH,3;sc=1-.10*np.exp(-((k-14)/2.)**2)+.03*np.exp(-((k-18.5)/2)**2);cx,cy=w*q/2,h*q/2;bw,bh=56*S*q*sc,78*S*q*sc;x0,x1,y0,y1=cx-bw/2,cx+bw/2,cy-bh/2,cy+bh/2;r=6*S*q*sc;lw=4.6*S*q*sc
    P=[(x0,y0),(x1,y0),(x1,y1),(cx,y1-bh*.28),(x0,y1)];I=[(cx+(x-cx)*(1-2*r/bw),cy+(y-cy)*(1-2*r/bh)) for x,y in P];F=Image.new('L',(w*q,h*q));d=ImageDraw.Draw(F);d.polygon(I,fill=255);d.line(I+[I[0],I[1]],fill=255,width=int(2*r),joint='curve')
    for x,y in I:d.ellipse((x-r,y-r,x+r,y+r),fill=255)
    F=np.asarray(F);e=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(int(2*lw)//2*2+1,)*2);L=F-np.minimum(F,cv2.erode(F,e));u=np.clip(k/13,0,1);u=1-(1-u)**2.4;R=28*S*q*sc;ox,oy=cx+10*S*q*(1-u),y0+bh*.735+46*S*q*(1-u)
    yy,xx=np.mgrid[:h*q,:w*q].astype(np.float32);C=np.clip((R-np.hypot(xx-ox,yy-oy))/(2*q)+.5,0,1)*.9*np.clip((30-k)/7,0,1)
    dn=lambda z:cv2.resize(z.astype(np.float32),(w,h),interpolation=cv2.INTER_AREA)[...,None];F,L,C=dn(F)/255,dn(L)/255,dn(C);wt=np.clip((k-12)/4,0,1);B=np.clip(L+(F-L).clip(0)*wt,0,1)
    x,y=(W-w)//2,int(MY*S-h/2);a=fr[y:y+h,x:x+w].astype(np.float32);gw=np.clip(cv2.GaussianBlur(B,(0,0),9)[...,None]*.75+cv2.GaussianBlur(C,(0,0),12)[...,None]*0,0,.6);gb=cv2.GaussianBlur(C,(0,0),10)[...,None]*.35;z=a*(1-gw)+np.array((245,240,235),np.float32)*gw;z=z*(1-gb)+np.array((225,150,70),np.float32)*gb
    z=z*(1-C)+np.array((206,148,74),np.float32)*C;z=z*(1-B)+255*B;ov=C*B*wt;z=z*(1-ov*.9)+np.array((255,210,134),np.float32)*ov*.9;ln=C*L*(1-wt)*.35;z=z*(1-ln)+np.array((255,205,140),np.float32)*ln
    fr[y:y+h,x:x+w]=(a*(1-al)+z*al+.5).clip(0,255).astype(np.uint8)
# ---------- камера ----------
Z=float(os.environ.get('ZM',1.04));PT=110;CAPY=351.;JB=[k for k in range(1,N) if FR[k]-FR[k-1]!=1];ED=[0]+JB+[N]
def path():
    F=FC[FR];x,y,lip,hl,hr,ht=(F[:,q].copy() for q in(1,2,3,6,7,8));seg=list(zip(ED,ED[1:]))
    def lp(z,sg):
        w=np.exp(-.5*(np.arange(-3*sg,3*sg+1)/sg)**2);w/=w.sum();return np.convolve(np.pad(z,3*sg,'edge'),w,'valid')
    ht=np.array([np.median(ht[max(0,i-3):i+4]) for i in range(N)]);X=np.concatenate([lp(x[p:q],20) for p,q in seg]);T=np.concatenate([lp(ht[p:q],12) for p,q in seg])-CAPY/Z;lx=360-360/Z
    def fix(C,F_,lo,hi):
        C=np.clip(C,lo,hi)
        for it in range(6):
            for (p,q),(p2,q2) in zip(seg,seg[1:]):
                d=(F_[p2]-C[p2])-(F_[q-1]-C[q-1]);n1=min(q-p,30);n2=min(q2-p2,30);C[q-n1:q]-=d/2*(.5-.5*np.cos(np.pi*np.linspace(0,1,n1)));C[p2:p2+n2]+=d/2*(.5+.5*np.cos(np.pi*np.linspace(0,1,n2)))
            C=np.clip(C,lo,hi)
            if it in(2,4,5):
                for p,q in seg:n=q-p;e=np.clip(np.minimum(np.arange(n),n-1-np.arange(n))/10,0,1);C[p:q]=C[p:q]*(1-e)+lp(C[p:q],5)*e
        return np.clip(C,lo,hi)
    cx=fix(X,x,360-lx,360+lx);top=fix(T,y,-PT+2,1280-1280/Z)
    L=(lip-top)*Z;hy=(ht-top)*Z;v=np.arange(N)<SAVE
    print('прыжок на склейках, px из 1080:',[(round(p2/30,2),round(((x[p2]-cx[p2])-(x[q-1]-cx[q-1]))*Z*S),round(((y[p2]-top[p2])-(y[q-1]-top[q-1]))*Z*S)) for (p,q),(p2,q2) in zip(seg,seg[1:])])
    print('верх кепки',np.percentile(hy,[0,2,50,98]).round(),'| губа',np.percentile(L,[2,50,98,100]).round(),'| губа при обложке, макс',round(L[v].max()),'верх обложки',CY0,'| губа при титрах, макс',round(L[~v].max()),'титр',SY-14,'| центр',np.percentile((x-cx)*Z+360,[2,50,98]).round(),'| скорость',round(max(abs(np.diff(cx[p:q])).max() for p,q in seg),1),round(max(abs(np.diff(top[p:q])).max() for p,q in seg),1))
    return cx,top
CX,TOP=path()
yy=np.arange(H)/S;u=np.clip((yy-300)/300,0,1);SCR=(float(os.environ.get('SCR',.55))+(1-float(os.environ.get('SCR',.55)))*(u*u*(3-2*u))).astype(np.float32)[:,None,None]
WL=np.load('wall.npy')[FR];TG=np.array((188.,206.,213.))      # стена одного тона во всём ролике: одна цветокоррекция на весь кадр
GN=np.concatenate([np.stack([np.convolve(np.pad(TG[c]/WL[p:q,c],12,'edge'),np.ones(25)/25,'valid') for c in range(3)],1) for p,q in zip(ED,ED[1:])]).astype(np.float32);print('поправка цвета',GN.min(0).round(2),GN.max(0).round(2))
rng=np.random.default_rng(1);DIT=rng.uniform(-.7,.7,(H,W,1)).astype(np.float32)
def draw(f,k):
    f=cv2.copyMakeBorder(f,PT,0,0,0,cv2.BORDER_REFLECT_101);z=S*Z;fr=cv2.warpAffine(f,np.float32([[z,0,W/2-z*CX[k]],[0,z,-z*(TOP[k]+PT)]]),(W,H),flags=cv2.INTER_LANCZOS4,borderMode=cv2.BORDER_REPLICATE)
    fr=(fr.astype(np.float32)*GN[k]*SCR+DIT+.5).clip(0,255).astype(np.uint8)
    if k<SAVE:
        al=[.35,.6,.85,1,1][min(k,4)]
        put(fr,BASE,WHT,al=al)
        cur=max([q for q in range(12) if k>=IS[q]],default=-1)
        for q in range(cur+1):
            if q<cur:put(fr,ITM[q],WHT)
            else:
                d=k-IS[q];a,b=XR[q];g=np.clip((d+1.2)/4-np.clip((np.arange(W)-a)/(b-a),0,1)*.9,0,1).astype(np.float32);put(fr,ITM[q]*g[None],ORG)      # буквы проявляются слева направо
        n=[n for c,n in CS if k>=c][-1];a,m=CC[n];x,y=int(round(CX0*S)),int(round(CY0*S));h,w=a.shape[:2];r=fr[y:y+h,x:x+w].astype(np.float32);fr[y:y+h,x:x+w]=(r*(1-m)+a*m+.5).astype(np.uint8)
    else:
        if k<CTA+6:bookmark(fr,k-SAVE,min(1,(k-SAVE+1)/3)*min(1,(CTA+6-k)/6))
        for a,b,t in SUB:
            if a<=k<b:
                A,o=LS[t];y=int((SY-40)*S);put(fr,A,WHT,.75,y)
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
print(sp.run(['python3','/home/claude/reels-temp/tools/mix_fon.py','voice.wav','aud0.wav'],capture_output=True,text=True).stdout.strip());sp.run('ffmpeg -v error -y -i aud0.wav -af alimiter=limit=0.82:level=disabled:attack=2:release=40 -c:a pcm_f32le aud.wav'.split(),check=True)
if sys.argv[1]=='--audio':sys.exit()
def part(j,k0,k1):
    c=cv2.VideoCapture(SRC);c.set(1,int(FR[k0]));cur=int(FR[k0])-1;f=None
    enc=sp.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r','30','-i','-','-c:v','libx264','-threads','1','-crf','17','-preset','veryfast','-vf','scale=out_color_matrix=bt709','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-pix_fmt','yuv420p',f'_p{j}.mp4'],stdin=sp.PIPE)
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
sp.run(['ffmpeg','-v','error','-y','-f','concat','-i','_l.txt','-i','aud.wav','-map','0:v','-map','1:a','-c:v','copy','-c:a','aac','-b:a','192k','-movflags','+faststart',sys.argv[1]],check=True);print('кадров',N)
