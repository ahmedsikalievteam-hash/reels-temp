import json,subprocess,sys,re,cv2,numpy as np
from concurrent.futures import ThreadPoolExecutor
from PIL import Image
sys.path.insert(0,"/home/claude/reels-temp/tools")
from sub_miter import render_sub
cv2.setNumThreads(1);W,H,K=1080,1920,1.5
PL=json.load(open('plan.json'));segs=PL['segs'];wd=PL['words'];N=sum(b-a for a,b in segs);FT='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
nz=lambda w:re.sub(r'[^а-я0-9]','',w.lower().replace('ё','е'))
TXT="""Если бы я мог|объяснить всем|кто делает|контент|просто одну|единственную|вещь|то это была бы|эта вещь|Не будь|эгоистом|ни в жизни|ни в контенте|Вот давай честно|Людям вообще|на тебя всё равно|Им интересно|они сами|Им интересно|что они с твоего|контента получат|Например|я выложил фотку|своего завтрака|Вообще всем|плевать|Никому от этого|нету никакой|пользы|Ну допустим|меня смотрят|мужики за 40|у которых|там давление|у которых|проблемы|с сердцем|Тогда я подаю|это так|«Три идеи|для завтрака|если следишь|за холестерином»|Всё|И вот теперь|им интересно|потому что это|про них|Так что если|ты постоянно|что-то выкладываешь|а просмотров|реакций|роста|продаж нет|Спроси себя честно|мой контент вообще|он реально|кому-то полезен|или он немного|про меня|любимого?|Если ты ведёшь|блог ради|клиентов|проверь ещё|и то что|ты им продаёшь|Поэтому напиши|слово «КАРТА»|мне в комментарии|Я скину тебе|бесплатную|Карту дохода|которая поможет|тебе разобраться|и с клиентами|и с продажами|и с продуктом|и с контентом"""
CH=[];i=0
for ph in TXT.split('|'):
    ws=re.split(r'[ -]',ph);got=[nz(w['w']) for w in wd[i:i+len(ws)]];ex=['сорок' if nz(x)=='40' else nz(x) for x in ws];assert got==ex,(got,ex,i)
    CH.append((max(0,int(round(wd[i]['t']*30))),ph));i+=len(ws)
assert i==len(wd),(i,len(wd))
CUT=[0]
for a,b in segs:CUT.append(CUT[-1]+b-a)
SF=[0]+[max(c for c in CUT if c<=round(s*30)+2) for s in PL['sec']];assert len(set(SF))==len(SF),SF
PJ=[j for j,(a,b) in enumerate(segs) if [a,b]==[1231,1235]][0];SF=[CUT[PJ] if f==CUT[PJ+1] else f for f in SF]   # план «нет» начинается с паузы
Z=[1.02,1.03,1.24,1.14,1.24,1.14,1.24,1.14,1.24,1.14,1.24,1.14,1.24]
o2s=[f for a,b in segs for f in range(a,b)];o2s[CUT[PJ]:CUT[PJ+1]]=range(1222,1226);CH=[(max([c for c in CUT if 0<f-c<=2] or [f]),t) for f,t in CH];LP=np.load('lips.npy');st=json.load(open('style.json'));TR=[]
for s,f0 in enumerate(SF):
    f1=SF[s+1] if s+1<len(SF) else N;fs=set(o2s[f0:f1]);q=LP[[int(r[0]) in fs for r in LP]];z=Z[s];lip=np.percentile(q[:,1],88);nx=np.median(q[:,3])
    x0=float(np.clip(nx-360/z,0,720-720/z));y0=float(np.clip(max(lip-st['lip']/z,q[:,1].max()-927/z),0,1280-1280/z));TR.append((z,x0,y0,(np.percentile(q[:,2],8)-y0)*z))
HOOK=SF[2]
def crop(a,y):
    ys=np.where(a[...,3].max(1)>0)[0];return slice(y+ys[0],y+ys[-1]+1),a[ys[0]:ys[-1]+1,:,:3].astype(np.float32),a[ys[0]:ys[-1]+1,:,3:].astype(np.float32)/255
def sub(t):
    OY=int(st['sb']*K)-90;im,ws=render_sub(FT,[t],W,150,size=st['ss']*K,track=st['st']*K,stroke=st['so']*K,bases=[st['sb']*K-OY],join='round',SS=3);return (*crop(np.array(im),OY),ws[0]/K)
SUB={t:sub(t) for _,t in CH}
def rr(x0,y0,x1,y1,r,yy,xx):
    dx=np.maximum(np.maximum(x0+r-xx,xx-(x1-r)),0);dy=np.maximum(np.maximum(y0+r-yy,yy-(y1-r)),0);return np.clip(r-np.hypot(dx,dy)+.5,0,1)
def head():
    y0=int(76*K);h=int(290*K);yy,xx=np.mgrid[y0:y0+h,0:W].astype(np.float32)+.5;rgb=np.zeros((h,W,3),np.float32);A=np.zeros((h,W,1),np.float32)
    c=np.array(Image.open('collage2.png').resize((round(562*K),round(146*K)),Image.LANCZOS)).astype(np.float32);x=round(79*K);y=round(86*K)-y0;rgb[y:y+c.shape[0],x:x+c.shape[1]]=c[...,2::-1];A[y:y+c.shape[0],x:x+c.shape[1]]=c[...,3:]/255
    L=["Одна вещь для всех,","кто делает контент"];B=[289,326];im,ws=render_sub('/home/claude/reels-temp/kit/fonts/rubik600.ttf',L,W,h,size=st['hs']*K,track=0,stroke=.01,bases=[v*K-y0 for v in B],join='round',SS=3);t=np.array(im)[...,3:].astype(np.float32)/255
    w1=max(ws)/2+16*K;p=rr(W/2-w1,254*K,W/2+w1,338*K,9*K,yy,xx)[...,None];rgb=rgb*(1-p)+252*p;A=np.maximum(A,p);rgb=rgb*(1-t);return slice(y0,y0+h),rgb,A,[w/K for w in ws]
HD=head()
wall=np.load('wall.npy');J=[0]+(np.where(np.abs(np.diff(wall,axis=0)).max(1)>4)[0]+1).tolist()+[len(wall)];ww=wall.copy()
for a_,b_ in zip(J,J[1:]):   # баланс белого прыгает за кадр: сглаживать только внутри участков
    for k in range(3):
        v=wall[a_:b_,k];p=min(4,(len(v)-1)//2);ww[a_:b_,k]=np.convolve(np.pad(v,p,'edge'),np.ones(2*p+1)/(2*p+1),'valid')
G=np.array(st['wall'])/ww
LUT=(((np.arange(256)/255.)**st['gam'])*255).astype(np.float32)
if __name__=="__main__":print('кадры',[(round(f/30,2),z) for f,z in zip(SF,Z)],'брови мин',[round(t[3]) for t in TR]);print('короткие',[(t,round((b[0]-f)/30,2)) for (f,t),b in zip(CH,CH[1:]+[(N,'')]) if b[0]-f<11]);print('макс титр',max((round(v[3]),t) for t,v in SUB.items()),'заголовок',[round(w) for w in HD[3]])
def frame(n,x,fi):
    s=max(i for i,f in enumerate(SF) if f<=n);z,x0,y0,_=TR[s]
    fr=cv2.warpAffine(x,np.float32([[z*K,0,-x0*z*K],[0,z*K,-y0*z*K]]),(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE);g=G[min(fi,len(G)-1)]
    lut=np.stack([(((np.arange(256)*g[k]).clip(0,255)/255.)**st['gam'])*255+.5 for k in range(3)],1).clip(0,255).astype(np.uint8)[None];fr=cv2.LUT(fr,lut)
    if n<HOOK:y,c,a,_=HD;fr[y]=(fr[y]*(1-a)+c*a+.5).astype(np.uint8)
    t=[c for c in CH if c[0]<=n]
    if t:y,c,a,_=SUB[t[-1][1]];fr[y]=(fr[y]*(1-a)+c*a+.5).astype(np.uint8)
    return fr
if __name__=="__main__":
    cap=cv2.VideoCapture('src.mp4')
    if sys.argv[1]=="still":
        for t in sys.argv[2].split(','):
            n=int(float(t)*30);cap.set(1,o2s[n]);cv2.imwrite(f'rf/s_{t}.png',frame(n,cap.read()[1],o2s[n]))
        sys.exit()
    enc=subprocess.Popen(f"ffmpeg -v error -y -f rawvideo -pix_fmt bgr24 -s {W}x{H} -r 30 -i - -i mix.wav -vf scale=out_color_matrix=bt709:out_range=tv -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:v libx264 -crf 17 -preset veryfast -pix_fmt yuv420p -c:a aac -b:a 192k -movflags +faststart {sys.argv[1]}".split(),stdin=subprocess.PIPE)
    ex=ThreadPoolExecutor(4);q=[];fi=-1;buf={}
    for n,f in enumerate(o2s):
        while fi<f:
            ok,x=cap.read();fi+=1;buf[fi]=x;buf.pop(fi-12,None)
        q.append(ex.submit(frame,n,buf[f],f))
        while len(q)>12:enc.stdin.write(q.pop(0).result().tobytes())
    for r in q:enc.stdin.write(r.result().tobytes())
    enc.stdin.close();enc.wait();json.dump([{"t":round(f/30,3),"text":t} for f,t in CH],open('subs.json','w'),ensure_ascii=False,indent=0);print('ok',N,N/30)
