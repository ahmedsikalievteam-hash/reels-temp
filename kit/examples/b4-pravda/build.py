import json,subprocess as sp,numpy as np,cv2,sys
from PIL import Image,ImageDraw,ImageFont
W,H,SR,S,Q=1080,1920,48000,1.5,4
f30=lambda t:int(round(t*30))
SRC='src30.mp4';START,END=8/30,52.40
SIL=[(4.80,5.82,.36),(10.28,10.83,.32),(13.84,18.70,.38),(21.47,22.25,.38),(25.57,27.75,.36),(30.61,32.67,.26),(34.39,35.90,.38),(40.74,41.43,.40),(46.79,47.50,.38),(49.32,49.83,.28)]
try:G=np.load('small.npy')
except FileNotFoundError:
    c=cv2.VideoCapture(SRC);G=[]
    while 1:
        ok,f=c.read()
        if not ok:break
        G.append(cv2.GaussianBlur(cv2.resize(f,(90,160),interpolation=3),(0,0),1))
    G=np.array(G);np.save('small.npy',G)
def best(a,b,k):
    n=f30((b-a)-k);return min((abs(G[i-1].astype(float)-G[i+n]).mean(),i,n) for i in range(int(np.ceil((a+.10)*30)),max(int((b-.08)*30)-n+1,int(np.ceil((a+.10)*30))+1)))
segs=[];c=START;DD=[]
for a,b,k in SIL:
    d,i,n=best(a,b,k);segs.append((c,i/30));c=(i+n)/30;DD.append(round(float(d),1))
segs.append((c,END));tot=sum(b-a for a,b in segs);N=int(tot*30+1e-6);segs[-1]=(c,END-(tot-N/30));TOT=N/30
J=np.cumsum([b-a for a,b in segs])[:-1]
def tm(t):
    o=0
    for a,b in segs:
        if t<a:return o
        if t<=b:return o+t-a
        o+=b-a
    return o
def inv(t):
    o=0
    for a,b in segs:
        if t<o+b-a-1e-9:return a+t-o
        o+=b-a
    return segs[-1][1]-.01
FR=[k for a,b in segs for k in range(f30(a),f30(a)+f30(b-a))];assert len(FR)==N and all(abs(a*30-round(a*30))<1e-6 for a,_ in segs)
json.dump(segs,open('cuts.json','w'));print('итог',round(TOT,2),'скачки',DD)
# ---- титры: (начало в исходнике, конец речи, строки)
T=[(.27,2.12,'ЗНАЕШЬ ЛЮДЕЙ|КОТОРЫЕ ГОРДЯТСЯ ТЕМ'),(2.16,4.80,'ЧТО ВСЕГДА РУБЯТ|ПРАВДУ-МАТКУ'),(5.82,7.0,'ЗАТО Я НЕ ЛИЦЕМЕР'),(7.08,8.40,'Я ГОВОРЮ КАК ЕСТЬ'),(8.83,9.56,'ОТКРОЮ СЕКРЕТ'),(9.59,10.28,'ТЫ НЕ МОЛОДЕЦ'),(10.83,12.42,'ТЫ ПРОСТО|НЕВОСПИТАННЫЙ ЧЕЛОВЕК'),(12.47,13.84,'С НУЛЕВОЙ ЭМПАТИЕЙ'),(18.70,20.42,'ЧЕСТНОСТЬ|О КОТОРОЙ НЕ ПРОСИЛИ'),(20.47,21.47,'ЭТО НЕ ДОБРОДЕТЕЛЬ'),(22.25,24.22,'ВЗРОСЛЫЙ МИР|ДЕРЖИТСЯ НА ТАКТЕ'),(24.57,25.57,'НА УМЕСТНОСТИ'),(27.75,28.5,'СКАЗАТЬ КОЛЛЕГЕ'),(28.55,29.75,'ЧТО ЕГО ИДЕЯ МУСОР'),(29.79,30.61,'ЭТО НЕ ЧЕСТНОСТЬ'),(32.67,34.39,'ЭТО САМОУТВЕРЖДЕНИЕ|ЗА ЧУЖОЙ СЧЁТ'),(35.90,36.78,'ЗАПОМНИ ПРАВИЛО'),(37.24,38.6,'ПРАВДА БЕЗ ЭМПАТИИ'),(38.71,40.74,'ЭТО ПРОСТО|ЖЕСТОКОСТЬ'),(41.43,43.15,'ЕСЛИ ТВОЯ ЧЕСТНОСТЬ|НЕ ПОМОГАЕТ ЧЕЛОВЕКУ'),(43.20,43.85,'СТАТЬ ЛУЧШЕ'),(44.15,45.43,'А ТОЛЬКО БЬЁТ|ПО БОЛЬНОМУ'),(45.71,46.79,'ОСТАВЬ ЕЁ ПРИ СЕБЕ'),(47.50,49.32,'УЧИСЬ ВОВРЕМЯ|МОЛЧАТЬ'),(49.83,51.25,'ПОТОМУ ЧТО ИМЕННО|ЭТО НАЗЫВАЕТСЯ'),(51.32,52.15,'ЭМОЦИОНАЛЬНЫМ|ИНТЕЛЛЕКТОМ')]
env=np.load('env.npy')
def on(t):
    k=int(t*100)
    if env[max(0,k-6):k+1].max()>-46 and env[k:k+4].min()>-50:return t
    for q in range(max(0,k-5),k+30):
        if env[q]>-46:return q/100
    return t
AA=[round(tm(on(a))*30)/30 for a,_,_ in T];AA[0]=0
BB=[]
for i,(a,b,_) in enumerate(T):
    nx=AA[i+1] if i+1<len(T) else TOT;e=tm(b)+.12;BB.append(nx if nx-e<.25 else round(e*30)/30)      # короткую паузу держим, в длинной гасим (как у автора)
json.dump([{'t':round(a,3),'text':s.replace('|',' ')} for a,(_,_,s) in zip(AA,T)],open('subs.json','w'),ensure_ascii=False)
print('самый короткий титр',min((round(b-a,2),t[2]) for a,b,t in zip(AA,BB,T)))
FN=lambda p,z:ImageFont.truetype(p,z)
F2=FN('/home/claude/fonts/manrope355.ttf',int(42.6*S*Q))
def down(im,w,h):
    a=np.asarray(im.convert('RGBa').resize((w,h),Image.LANCZOS)).astype(np.float32);al=a[...,3:]/255;return np.where(al>0,a[...,2::-1]/np.maximum(al,1e-3),0).clip(0,255),al
def sub(s):
    L=s.split('|');h=int(140*S);im=Image.new('RGBA',(W*Q,h*Q));d=ImageDraw.Draw(im);k=S*Q;y0=873
    for i,t in enumerate(L):
        base=(957.5 if len(L)==1 else 930.5+59*i)
        b=d.textbbox((0,0),t,font=F2,anchor='ls');d.text((360*k-(b[0]+b[2])/2,(base-y0)*k),t,font=F2,fill=(255,255,255,255),anchor='ls')
        WM.append((b[2]-b[0])/k)
    c,a=down(im,W,h);sh=cv2.GaussianBlur(a[...,0],(0,0),5)[...,None]*.55      # мягкая тень, чтобы тонкие буквы читались
    return int(y0*S),a,np.clip(sh,0,1)
WM=[];SUBS=[sub(t[2]) for t in T];print('ширина титров макс',round(max(WM)/7.2),'%')
BB[-1]=TOT+1      # последний титр держим до конца
# ---- картинки: по словам, как у автора
near=lambda t:min(J,key=lambda x:abs(x-t))
j=lambda t:near(tm(t)) if abs(near(tm(t))-tm(t))<.45 else tm(t)
IM=[('p1',j(5.82),j(8.83)),('p2',tm(19.27)-.03,j(22.25)),('p4',j(27.75),AA[[q[2] for q in T].index('ЭТО НЕ ЧЕСТНОСТЬ')]),('p5',j(32.67),j(35.90)),('p6',tm(42.43)-.03,tm(45.71)-.06)]
IM=[(n,f30(a)/30,f30(b)/30) for n,a,b in IM];PIC={n:cv2.imread(f'bg/{n}.png') for n,_,_ in IM};print('картинки',[(n,round(a,2),round(b,2)) for n,a,b in IM])
for i,(a,b) in enumerate(zip(AA,BB)):      # титр прошлой фразы не висит после смены картинки
    for q in [x for im in IM for x in im[1:]]:
        if a+.3<q<b and tm(T[i][1])<=q+.05:BB[i]=q
# ---- кнопка подписки (анимация автора: цикл 46 кадров)
B0=f30(tm(47.50))
MB='/home/claude/fonts/montserrat700.ttf'
hn=cv2.resize(cv2.imread('bg/hand.png'),None,fx=6,fy=6,interpolation=cv2.INTER_CUBIC).min(2).astype(np.float32);hh=hn.shape[0]
hn=np.where(np.arange(hh)[:,None]<13*6,np.clip((hn-228)/22,0,1),np.clip((hn-60)/150,0,1));n_,lb,st,_=cv2.connectedComponentsWithStats((hn>.4).astype(np.uint8));hn=hn*cv2.dilate((lb==1+np.argmax(st[1:,4])).astype(np.uint8),np.ones((9,9)))
hn=np.pad(hn,30);ho=cv2.GaussianBlur(cv2.dilate((hn>.5).astype(np.float32),cv2.getStructuringElement(2,(17,17))),(0,0),2);hn=cv2.GaussianBlur(hn,(0,0),2)
bl=cv2.resize(cv2.imread('bg/bell.png'),None,fx=6,fy=6,interpolation=cv2.INTER_CUBIC)[...,0].astype(np.float32);bl=np.clip((bl-40)/180,0,1)
def btn(red):
    k=S*4;w,h=330,64;im=Image.new('RGBA',(int(w*k),int(h*k)));d=ImageDraw.Draw(im)
    d.rounded_rectangle([0,0,w*k-1,h*k-1],h*k/2,fill=(254,0,0,255) if red else (214,214,214,255));f=FN(MB,int(29*k));t='Вы подписаны' if red else 'Подписаться';col=(255,255,255,255) if red else (92,92,92,255)
    tw=f.getlength(t)/k;ic=42 if red else 19;x=(w-tw-12-ic)/2;d.text((x*k,h/2*k),t,font=f,fill=col,anchor='lm')
    x+=tw+12
    if red:
        b=cv2.resize(bl,(int(42*k),int(40*k)),interpolation=3);im.paste(Image.new('RGBA',b.shape[::-1],(255,255,255,255)),(int(x*k),int(12*k)),Image.fromarray((b*255).astype(np.uint8)))
    else:d.line([(x*k,29*k),((x+9)*k,38*k),((x+18)*k,29*k)],fill=col,width=int(3*k),joint='curve')
    a=np.asarray(im).astype(np.float32);return a[...,2::-1],a[...,3]/255
BT=[btn(0),btn(1)];CX,CY=360*S,1055*S
def warp(rgb,a,sc,cx,cy,fr):
    h,w=a.shape;s=sc
    nw,nh=max(1,int(round(w*s))),max(1,int(round(h*s)));al=cv2.resize(a,(nw,nh),interpolation=3)[...,None]
    c=cv2.resize(rgb,(nw,nh),interpolation=3) if rgb.ndim==3 else rgb[None,None]
    x=int(round(cx-nw/2));y=int(round(cy-nh/2));r=fr[y:y+nh,x:x+nw];fr[y:y+nh,x:x+nw]=(r*(1-al)+c*al+.5).astype(np.uint8)
def button(fr,k):
    if (N-1-B0)//46*46+30>N-10 or (N-1-B0)%46<30:LC=(N-1-B0)//46*46      # начатый в конце цикл не показываем: остаётся «Вы подписаны»
    else:LC=10**9
    p=45 if k>=LC else k%46;red=p>=30
    sc=1 if p<23 else np.interp(p,[22,23,24,26,29],[.99,.95,.9,.82,.82]) if p<30 else np.interp(p,[30,32,35],[1,1.12,1])
    warp(*BT[red],sc/4,CX,CY,fr)
    if p>=1:
        z=np.interp(p,[1,2,5,16,20,22,24],[.05,.3,1,1,.88,.8,1])
        y=np.interp(p,[5,8,15,46],[1115,1115,1089,1089])       # подъезжает снизу и нажимает
        s=S/6*z;w_=int(round(hn.shape[1]*s))
        warp(np.array([12.,12.,12.]),ho,s,CX+4*S,y*S,fr);warp(np.array([255.,255.,255.]),hn,s,CX+4*S,y*S,fr)
# ---- картинка: лёгкая тёплая тёмная тонировка под картинки автора
yy,xx=np.mgrid[0:H,0:W].astype(np.float32);vg=1-.58*np.clip(np.hypot((xx-W/2)/(W*.78),(yy-H*.40)/(H*.62))-.45,0,1);vg=vg[...,None]
TG=np.zeros((256,3),np.float32);v=np.arange(256)/255.
cur=np.clip(v*(.86+.22*v),0,1)
for ch,(g,l) in enumerate(((.90,-.004),(.945,-.002),(1.045,.006))):TG[:,ch]=np.clip((cur*g+l*(1-v))*255,0,255)
def grade(f):
    o=np.stack([TG[f[...,c],c] for c in range(3)],-1);return o*vg
rng=np.random.default_rng(1);DN=rng.random((H,W,1),np.float32)-.5
def draw(f,t):
    pic=next((n for n,a,b in IM if a<=t+1e-6<b),None)
    if pic:fr=PIC[pic].copy()
    else:fr=np.clip(grade(cv2.resize(f,(W,H),interpolation=cv2.INTER_LANCZOS4))+DN+.5,0,255).astype(np.uint8)
    for a0,b0,(y,a,sh) in zip(AA,BB,SUBS):
        if a0<=t+1e-6<b0:r=fr[y:y+a.shape[0]].astype(np.float32);fr[y:y+a.shape[0]]=(r*(1-sh)*(1-a)+255*a+.5).astype(np.uint8)
    if t*30>=B0-1e-3:button(fr,int(round(t*30))-B0)
    return fr
if sys.argv[1]=='--still':
    cap=cv2.VideoCapture(SRC)
    for t in map(float,sys.argv[2].split(',')):
        cap.set(1,FR[f30(t)]);cv2.imwrite(f'rf/st_{t}.png',draw(cap.read()[1],f30(t)/30))
    sys.exit()
rd=lambda p,*x:np.frombuffer(sp.run(['ffmpeg','-v','error',*x,'-i',p,'-ac','2','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout,np.float32).reshape(-1,2).copy()
a=rd('src.mp4');A=[]
for s,e in segs:
    x=a[int(round(s*SR)):int(round(s*SR))+int(round((e-s)*SR))].copy();n=384;r=np.linspace(0,1,n)[:,None]
    if s==START:x[:240]*=np.linspace(0,1,240)[:,None]
    else:x[:n]*=r
    x[-n:]*=r[::-1];A.append(x)
v=np.concatenate(A);v=np.pad(v,((0,max(0,int(TOT*SR)-len(v))),(0,0)))[:int(TOT*SR)]
sp.run(['ffmpeg','-v','error','-y','-f','f32le','-ac','2','-ar',str(SR),'-i','-','-c:a','pcm_f32le','voice.wav'],input=v.astype(np.float32).tobytes(),check=True)
print(sp.run(['python3','/home/claude/reels-temp/tools/mix_fon.py','voice.wav','aud.wav'],capture_output=True,text=True).stdout.strip())
if sys.argv[1]=='--audio':sys.exit()
def part(jn,k0,k1):
    cap=cv2.VideoCapture(SRC);want=FR[k0:k1];cap.set(1,want[0]);cur=want[0]-1;f=None
    enc=sp.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r','30','-i','-','-c:v','libx264','-threads','1','-crf','16','-preset','veryfast','-vf','scale=out_color_matrix=bt709','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-pix_fmt','yuv420p',f'_p{jn}.mp4'],stdin=sp.PIPE)
    for k,w in zip(range(k0,k1),want):
        while cur<w:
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
