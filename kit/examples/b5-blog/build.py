import json,subprocess as sp,numpy as np,cv2,sys
from PIL import Image,ImageDraw,ImageFont
W,H,SR,S,Q=1080,1920,48000,1.5,4
f30=lambda t:int(round(t*30));SRC='src.mp4';START,END=10/30,85.567
# (конец голоса, начало голоса, оставить паузы); SPEC — точный рез внутри речи
SIL=[(8.33,16.53,.17),(21.65,21.955,.16),(23.225,23.595,.16),(25.035,25.64,.16),(26.805,27.13,.13),(29.305,29.92,.16),(35.41,35.83,.12),(38.095,38.655,.15),(41.52,45.53,.18),(48.04,48.335,.13),(51.20,56.54,.18),(59.91,60.475,.16),(62.13,64.04,.18),(33.99,34.32,.14),(66.14,66.35,.11),(71.58,71.89,.15),(73.28,73.54,.14),(78.42,78.645,.13),(80.29,80.55,.14),(68.725,69.11,.15),(75.38,75.84,.16)]
SIL.sort()
SPEC=[(6.475,18),(941/30,8)]     # второй рез — пауза с поворотом головы «спокойно / по-человечески»
try:G=np.load('small.npy')
except FileNotFoundError:
    c=cv2.VideoCapture(SRC);G=[]
    while 1:
        ok,f=c.read()
        if not ok:break
        G.append(cv2.GaussianBlur(cv2.resize(f,(90,160),interpolation=3),(0,0),1))
    G=np.array(G);np.save('small.npy',G)
def best(a,b,k):
    n=int((b-a-k)*30+.5);lo=int(np.ceil((a+.045)*30-1e-6));hi=int((b-.045)*30+1e-6)-n
    while hi<lo:n-=1;hi+=1
    return min((abs(G[i-1].astype(float)-G[i+n]).mean(),i,n) for i in range(lo,hi+1))
cuts=[];
for a,b,k in SIL:d,i,n=best(a,b,k);cuts.append((i/30,n,i,round(float(d),1)))
for a,n in SPEC:i=f30(a);cuts.append((a,n,i,round(float(abs(G[i-1].astype(float)-G[i+n]).mean()),1)))
cuts.sort();FR=[];AS=[];c=START;ci=f30(START)
for a,n,i,d in cuts:AS.append((c,a));FR+=range(ci,i);c=a+n/30;ci=i+n
e=f30(END);FR+=range(ci,e);N=len(FR);TOT=N/30
AS.append((c,c+TOT-sum(b-a for a,b in AS)));assert all(y-x==1 or y-x>=3 for x,y in zip(FR,FR[1:]))
J=np.cumsum([b-a for a,b in AS])[:-1];json.dump(AS,open('cuts.json','w'));print('паузы остались',[round((i/30-a)+(b-(i+n)/30),2) for (a,b,_),(i0,n,i,_) in zip(SIL,[x for x in cuts if x[0] not in [q[0] for q in SPEC]])]);print('итог',round(TOT,2),'скачки',[x[3] for x in cuts])
def tm(t):
    o=0
    for a,b in AS:
        if t<a:return o
        if t<=b:return o+t-a
        o+=b-a
    return o
TX='''Вот смотри: клиент, партнёр, человек, с_которым ты потом сделаешь какое-то большое дело. Они уже где-то есть. Просто они про_тебя не_знают. И_пока ты молчишь, у_них просто нет шанса на_тебя наткнуться. А_когда ты спокойно, по-человечески показываешь, что_ты умеешь и_как думаешь, то_твои люди тебя находят. И_все твои возможности приходят сами, как побочный эффект. Следующий год должен стать тем годом, когда ты наконец-то перестанешь бояться, что тебя увидят. Разреши себе быть новичком. Пробуй, ошибайся, снимай криво. Я_по себе знаю: оно того стоит. А_теперь самое главное: когда тебя найдут, должно быть чётко понятно, за_что тебе платить. На_этом многие и_теряют деньги: есть много блогеров, которые набирают просмотры, но у_них особо никто не_покупает. И_если у_тебя так~же или ты боишься, что у_тебя будет так~же, то_напиши слово «БЛОГ» в_комментариях. Я_скину тебе абсолютно бесплатную диагностику: она тебе за_минуту покажет, где именно ты застрял.'''.split()
if sys.argv[1]=='--cuts':print(cuts);sys.exit()
WD=json.load(open('g_raw.json'));inn=lambda w:any(a-.05<=w['s']<b for a,b in AS) and w['s']>16.4
WD=[w for w in WD if inn(w)];nz=lambda x:x.lower().strip(',.?!«»:—').replace('ё','е');ALT={'этом':'это'}
env=np.load('env.npy')
def on(t):
    k=int(t*100)
    if env[max(0,k-6):k+1].max()>-46 and env[k:k+4].min()>-52:return t
    for q in range(max(0,k-5),k+30):
        if env[q]>-46:return q/100
    return t
P=[];i=0
for x in TX:
    x0=x;parts=[nz(p) for p in x.replace('~','').replace('-','_').split('_')];st=WD[i]['s']
    if x=='И_если':parts=parts[1:]
    for p in parts:
        assert ALT.get(p,p)==WD[i]['w'],(x,p,WD[i]);i+=1
    if x=='И_если':st=75.84
    P.append([on(st),WD[i-1]['e'],x.replace('_',' ').replace('~',' ')])
assert i==len(WD),(i,WD[i:])
AA=[round(tm(a)*30)/30 for a,_,_ in P]
for q in range(1,len(AA)):AA[q]=max(AA[q],AA[q-1]+3/30)
BB=[]
for q,(a,b,_) in enumerate(P):
    nx=AA[q+1] if q+1<len(P) else TOT+1;ee=tm(b)+.12;BB.append(nx if nx-ee<.25 or q+1==len(P) else round(ee*30)/30)
print('слов',len(P),'короче 0,13 с:',[(p[2],round(b-a,2)) for a,b,p in zip(AA,BB,P) if b-a<.13])
T0=AA[0]-1/30
json.dump([{'t':0,'text':'Вести блог нужно, чтобы возможностям было проще тебя найти'}]+[{'t':round(a,3),'text':p[2]} for a,p in zip(AA,P)],open('subs.json','w'),ensure_ascii=False)
FX,FY=41.0,52.6     # STIX Two 500, ужат по ширине до пропорций узкого Garamond автора
F=ImageFont.truetype('/home/claude/fonts/stix2-500.ttf',int(FY*S*Q));mx=0
def word(s):
    global mx
    big=1.75 if 'БЛОГ' in s else 1.0;f=F.font_variant(size=int(F.size*big)) if big>1 else F;h=int(150*S);im=Image.new('L',(2600*2,h*Q));d=ImageDraw.Draw(im);base=(975-895)*S*Q+(8*S*Q if big>1 else 0)
    d.text((300,base),s,font=f,fill=255,anchor='ls');b=im.getbbox();a=np.asarray(im)[:,b[0]:b[2]];w=int(round((b[2]-b[0])/Q*FX/FY));mx=max(mx,w/S)
    a=cv2.resize(a,(w,h),interpolation=cv2.INTER_AREA).astype(np.float32)/255;A=np.zeros((h,W),np.float32);x=(W-w)//2;A[:,x:x+w]=a
    sh=np.clip(cv2.GaussianBlur(A,(0,0),3)*.55+cv2.GaussianBlur(A,(0,0),11)*.75,0,.62)
    return int(895*S),A[...,None],sh[...,None]
WL=[word(p[2]) for p in P];print('слово макс',round(mx),'px из 720')
inter=lambda z,w,op=14:(lambda f:(f.set_variation_by_axes([op,w]),f)[1])(ImageFont.truetype('/home/claude/fonts/inter.ttf',int(z*S*Q)))
def plate():
    k=S*Q;z=33.
    while inter(z,700,20).getlength('The point of posting online')/k>400:z-=.1
    B=inter(z,700,20);L=['Вести блог нужно,','чтобы возможностям','было проще тебя найти'];ww=[B.getlength(l,features=['cv11'])/k for l in L];pw=max(462,max(ww)+66);x0=360-pw/2;x1=360+pw/2;y0,y1=850,1036;print('плашка',round(z,1),[round(q) for q in ww],round(pw))
    im=Image.new('RGB',(int(pw*k),int((y1-y0)*k)),(253,253,253));d=ImageDraw.Draw(im);d.text((pw*k/2,35*k),'14 декабря 2026 г. в 16:44',font=inter(17.6,400),fill=(150,150,152),anchor='ms',features=['cv11'])
    for q,l in enumerate(L):d.text((33.5*k,(80+43.3*q)*k),l,font=B,fill=(62,62,64),anchor='ls',features=['cv11'])
    a=np.asarray(im.resize((int(pw*S),int((y1-y0)*S)),Image.LANCZOS))[...,::-1];return int(x0*S),int(y0*S),a
PL=plate()
# ---- виртуальная камера: плавно ведёт лицо по центру, на склейке лицо остаётся на месте, макушка целая
Z=1.16;TRK=np.load('track.npy');JB=[k for k in range(1,N) if FR[k]-FR[k-1]!=1];ED=[0]+JB+[N]
def path():
    x,y,hr=(TRK[FR,q].copy() for q in(1,2,3))
    for v in(x,y):                                    # выбросы трекера
        for q0,q1 in zip(ED,ED[1:]):
            z=v[q0:q1];m=np.array([np.median(z[max(0,i-4):i+5]) for i in range(len(z))]);ok=abs(z-m)<=14;ok[:6]=True;ok[-6:]=True;v[q0:q1]=np.where(ok,z,m)
    def lp(z,sg):
        p=min(len(z)-1,3*sg);w=np.exp(-.5*(np.arange(-3*sg,3*sg+1)/sg)**2);w/=w.sum();return np.convolve(np.pad(z,3*sg,'edge'),w,'valid')
    seg=list(zip(ED,ED[1:]));lx,ly=360-360/Z,640-640/Z
    X=np.concatenate([lp(x[p:q],22) for p,q in seg]);hm=np.concatenate([np.array([hr[p:q][max(0,i-12):i+13].min() for i in range(q-p)]) for p,q in seg])
    capt=np.clip(np.concatenate([lp(hm[p:q],8) for p,q in seg])-20,0,2*ly);T=np.minimum(16,capt)
    # прыжок лица на склейке меряем прямо по двум кадрам: нос и глаза отдельно, берём нос
    cap=cv2.VideoCapture(SRC);gf=lambda k:(cap.set(1,k),cv2.cvtColor(cap.read()[1],6))[1];DN={}
    for k in JB:
        A,B=gf(FR[k-1]),gf(FR[k]);cx0,cy0=int(TRK[FR[k-1],1]),int(TRK[FR[k-1],2]);res=[]
        for (x0,y0,x1,y1) in((-60,0,60,110),(-75,-20,75,150),(-45,20,45,100)):
            Y0,X0=cy0+y0,cx0+x0;t=A[Y0:cy0+y1,X0:cx0+x1];bb=(-1,)
            for sc in(.94,1,1.06):
                t2=cv2.resize(t,None,fx=sc,fy=sc);r=B[max(0,Y0-90):cy0+y1+90,max(0,X0-120):cx0+x1+120];m=cv2.matchTemplate(r,t2,cv2.TM_CCOEFF_NORMED);_,v,_,(px,py)=cv2.minMaxLoc(m)
                if v>bb[0]:bb=(v,max(0,X0-120)+px+t2.shape[1]/2-(X0+t.shape[1]/2),max(0,Y0-90)+py+t2.shape[0]/2-(Y0+t.shape[0]/2))
            res.append(bb)
        res=np.array(res);DN[k]=(float(np.median(res[:,1])),float(np.median(res[:,2])),float(res[:,0].max()),float(np.ptp(res[:,1])))
    kt=min(JB,key=lambda k:abs(FR[k]-949));DN[kt]=(DN[kt][0]*.62,)+DN[kt][1:]      # голова поворачивается: держим середину между носом и волосами
    HX=np.load('hairx.npy')[FR].astype(float);half=360/Z
    def fix(C,F,lo,hi,ax=0):
        C=np.clip(C,lo,hi)
        for it in range(6):
            for k,(p,q),(p2,q2) in zip(JB,seg,seg[1:]):
                d=DN[k][ax]-(C[k]-C[k-1]);u=.5             # на сколько лицо прыгнет в кадре
                n1=min(q-p,38);n2=min(q2-p2,38);r=.5-.5*np.cos(np.pi*np.linspace(0,1,n1));C[q-n1:q]-=d*u*r;C[p2:p2+n2]+=d*(1-u)*(.5+.5*np.cos(np.pi*np.linspace(0,1,n2)))
            C=np.clip(C,lo,hi)
            if it in(2,4,5):                             # мягкий старт и остановка камеры, края куска не трогаем
                for p,q in seg:
                    n=q-p;e=np.clip(np.minimum(np.arange(n),n-1-np.arange(n))/10,0,1);C[p:q]=C[p:q]*(1-e)+lp(C[p:q],6)*e
        return np.clip(C,lo,hi)
    mn=lambda z,f:np.concatenate([lp(np.array([f(z[p:q][max(0,i-9):i+10]) for i in range(q-p)]),5) for p,q in seg])
    hi=np.clip(mn(HX[:,0],np.min)-9+half,360-lx,360+lx);lo=np.clip(mn(HX[:,1],np.max)+9-half,360-lx,360+lx);bad=lo>hi;mid=(lo+hi)/2;lo=np.where(bad,mid,lo);hi=np.where(bad,mid,hi)      # волосы не режутся боками
    CX=fix(np.clip(X,lo,hi),x,lo,hi,0);top=fix(T,y,0,capt,1)
    print('прыжок лица, px из 1080 (точность совпадения, разброс):',[(round(k/30,2),round((DN[k][0]-(CX[k]-CX[k-1]))*Z*S),round((DN[k][1]-(top[k]-top[k-1]))*Z*S),round(DN[k][2],2),round(DN[k][3])) for k in JB]);wl=(HX[:,0]-(CX-half))*Z;wr=((CX+half)-HX[:,1])*Z;print('волосы у бока <4 px: слева',int((wl<4).sum()),'справа',int((wr<4).sum()),'кадров');out=(x-CX)*Z+360
    print('центр лица: медиана',round(float(np.median(out))),'крайние',np.percentile(out,[2,98]).round(),'| запас над волосами, мин',round(float(((hr-top)*Z).min())),'медиана',round(float(np.median((hr-top)*Z))),'| ускорение макс',round(float(max(abs(np.diff(CX[p:q],2)).max() for p,q in seg))*Z*S,1),round(float(max(abs(np.diff(top[p:q],2)).max() for p,q in seg))*Z*S,1),'| скорость камеры макс px/кадр',round(float(max(abs(np.diff(CX[p:q])).max() for p,q in seg)),1))
    return CX,top
CX,TOPY=path()
def draw(f,t):
    k=min(N-1,f30(t));z=S*Z;fr=cv2.warpAffine(f,np.float32([[z,0,W/2-z*CX[k]],[0,z,-z*TOPY[k]]]),(W,H),flags=cv2.INTER_LANCZOS4,borderMode=cv2.BORDER_REFLECT_101)
    if t<T0-1e-6:x,y,a=PL;fr[y:y+a.shape[0],x:x+a.shape[1]]=a
    else:
        for a0,b0,(y,A,sh) in zip(AA,BB,WL):
            if a0<=t+1e-6<b0:r=fr[y:y+A.shape[0]].astype(np.float32);fr[y:y+A.shape[0]]=(r*(1-sh)*(1-A)+np.array([250,253,255])*A+.5).astype(np.uint8);break
    return fr
if sys.argv[1]=='--still':
    cap=cv2.VideoCapture(SRC)
    for t in map(float,sys.argv[2].split(',')):cap.set(1,FR[f30(t)]);cv2.imwrite(f'rf/st_{t}.png',draw(cap.read()[1],f30(t)/30))
    sys.exit()
rd=lambda p,*x:np.frombuffer(sp.run(['ffmpeg','-v','error',*x,'-i',p,'-ac','2','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout,np.float32).reshape(-1,2).copy()
a=rd(SRC);A=[]
for s,e in AS:
    x=a[int(round(s*SR)):int(round(s*SR))+int(round((e-s)*SR))].copy();r=np.linspace(0,1,384)[:,None];x[:384]*=r;x[-384:]*=r[::-1];A.append(x)
v=np.concatenate(A);v=np.pad(v,((0,max(0,int(TOT*SR)-len(v))),(0,0)))[:int(TOT*SR)]
sp.run(['ffmpeg','-v','error','-y','-f','f32le','-ac','2','-ar',str(SR),'-i','-','-c:a','pcm_f32le','voice.wav'],input=v.astype(np.float32).tobytes(),check=True)
print(sp.run(['python3','/home/claude/reels-temp/tools/mix_fon.py','voice.wav','aud.wav'],capture_output=True,text=True).stdout.strip())
if sys.argv[1]=='--audio':sys.exit()
def part(j,k0,k1):
    cap=cv2.VideoCapture(SRC);cap.set(1,FR[k0]);cur=FR[k0]-1;f=None
    enc=sp.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r','30','-i','-','-c:v','libx264','-threads','1','-crf','17','-preset','veryfast','-vf','scale=out_color_matrix=bt709','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-pix_fmt','yuv420p',f'_p{j}.mp4'],stdin=sp.PIPE)
    for k in range(k0,k1):
        while cur<FR[k]:
            ok,z=cap.read()
            if not ok:break
            f=z;cur+=1
        enc.stdin.write(draw(f,k/30).tobytes())
    enc.stdin.close();enc.wait()
import multiprocessing as mp
cv2.setNumThreads(1);E=[N*q//4 for q in range(5)]
pr=[mp.get_context('fork').Process(target=part,args=(q,E[q],E[q+1])) for q in range(4)];[p.start() for p in pr];[p.join() for p in pr];assert all(p.exitcode==0 for p in pr)
open('_l.txt','w').write(''.join(f"file '_p{q}.mp4'\n" for q in range(4)))
sp.run(['ffmpeg','-v','error','-y','-f','concat','-i','_l.txt','-i','aud.wav','-map','0:v','-map','1:a','-c:v','copy','-c:a','aac','-b:a','192k','-movflags','+faststart',sys.argv[1]],check=True);print('кадров',N)
