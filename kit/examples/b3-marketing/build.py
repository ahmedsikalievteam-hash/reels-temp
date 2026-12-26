import json,subprocess as sp,numpy as np,cv2,sys
from PIL import Image,ImageDraw,ImageFont
from matte import matte
cv2.setNumThreads(4)
W,H,SR,S=1080,1920,48000,1.5
MUS=-1.5   # фон относительно голоса, дБ (обычно −4,5; Ахмед просил громче)
f30=lambda t:int(round(t*30))
SIL=[(5.12,5.77,.34),(15.04,15.66,.32),(23.82,24.58,.34),(27.01,27.49,.26),(34.38,34.95,.32),(38.09,38.63,.32),(41.72,42.16,.24),(44.97,45.70,.32),(49.02,49.92,.36),(53.38,53.97,.28),(56.17,56.66,.27),(60.60,61.36,.34),(64.67,65.25,.32)]
SPEC=[(16.395,46),(21.13,15)]      # лишние «я» и «там»: точка реза и сколько кадров выкинуть
START,END=.24,69.92
# ---- выбор места реза по картинке
try:G=np.load('small.npy')
except FileNotFoundError:
    c=cv2.VideoCapture('src.mp4');G=[]
    while 1:
        ok,f=c.read()
        if not ok:break
        G.append(cv2.GaussianBlur(cv2.resize(f,(90,160),interpolation=3),(0,0),1))
    G=np.array(G);np.save('small.npy',G)
def best(a,b,k):
    n=f30((b-a)-k);r=[]
    for i in range(int(np.ceil((a+.10)*30)),int((b-.08)*30)-n+1):r.append((abs(G[i-1].astype(float)-G[i+n]).mean(),i,n))
    return min(r)
cuts=[(a,n,0) for a,n in SPEC]
for a,b,k in SIL:
    d,i,n=best(a,b,k);cuts.append((i/30,n,d))
cuts.sort();segs=[];c=START
for a,n,d in cuts:segs.append((c,a));c=a+n/30
segs.append((c,END))
# длина первого/последнего куска — под целое число кадров
tot=sum(b-a for a,b in segs);N=int(tot*30);segs[-1]=(segs[-1][0],segs[-1][1]-(tot-N/30));TOT=N/30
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
json.dump(segs,open('cuts.json','w'));print('итог',round(TOT,2),'кусков',len(segs),'скачки',[round(d,1) for *_,d in cuts])
# ---- фразы
PH='''как стать реально сильным в маркетинге?
эта инструкция подойдёт даже для полных чайников.
первое — знай свою аудиторию, как свои пять пальцев.
если ты не знаешь, кому продаёшь, как у них проходит день
и сколько они обычно тратят,
то ты стреляешь из лука с закрытыми глазами.
вот и всё.
в своих проектах я вижу это постоянно.
проблема часто не в продукте,
а в том, что его предлагают просто не тем людям.
второе — пойми, как выглядит сильный креатив:
научись превращать идею в сильное предложение,
картинку или историю.
третье — научись и органике, и рекламе.
органика — это тест,
а рекламой ты разгоняешь то, что уже продаёт.
и последнее:
в какой-то момент ты понимаешь,
что продаёшь уже не продукт,
и ты знаешь, как работает маркетинг,
и можешь продать что угодно,
если есть сильный оффер,
ты знаешь, кому продаёшь, и у тебя есть система.
я больше 8 лет в маркетинге,
больше 100 проектов,
и вижу, что у каждого проседает что-то своё.
и чтобы не учить всему подряд,
сначала найди своё слабое место.
напиши слово «КАРТА» в комментариях,
я скину тебе бесплатную диагностику.
пройди её, пойми, что у тебя отстаёт,
и реши с помощью моей системы.'''.split('\n')
WD=[w for w in json.load(open('g_raw.json')) if not 16.7<w['s']<17.6 and not (w['w']=='там' and 21<w['s']<21.4)]
nz=lambda x:x.lower().strip(',.?!«»:—').replace('ё','е')
ALT={'8':'восьми','100':'ста','оффер':'офер','системы':'систем'}
env=np.load('env.npy');TH=-50
def on(t):
    k=int(t*100)
    if env[max(0,k-6):k+1].max()>TH and env[k:k+4].min()>TH:return t
    for q in range(max(0,k-5),k+35):
        if env[q]>TH:return q/100
    return t
P=[];i=0
for p in PH:
    toks=[]
    for x in p.split():
        if x=='—':toks[-1][0]+=' —';continue
        if '-' in x:
            assert [WD[i]['w'],WD[i+1]['w']]==nz(x).split('-'),(x,WD[i]);toks.append([x,WD[i]['s']]);i+=2;continue
        assert ALT.get(nz(x),nz(x))==WD[i]['w'] or (nz(x),WD[i]['w'])==('ты','и'),(x,WD[i]);toks.append([x,WD[i]['s']]);i+=1
    toks[0][1]=17.945 if toks[0][0]=='в' and 17.9<toks[0][1]<18 else on(toks[0][1]);P.append([(x,tm(t)) for x,t in toks])
assert i==len(WD),(i,len(WD))
json.dump([{'t':round(p[0][1],3),'text':' '.join(x for x,_ in p)} for p in P],open('subs.json','w'),ensure_ascii=False)
# ---- сцены
def at(k):
    k=next(i for i,p in enumerate(P) if ' '.join(x for x,_ in p).startswith(k))
    t=P[k][0][1]-.08;j=[x for x in J if t-.35<x<=t+.08];return f30(j[-1] if j else t)/30
SC=[(0,'s1'),(at('первое'),'s2'),(at('второе'),'s3'),(at('третье'),'s4'),(at('и последнее'),'s5'),(at('я больше'),'s1')];T_KARTA=at('напиши слово');T_HEAD=SC[1][0]
print('сцены',[(round(t,2),n) for t,n in SC],'карта',round(T_KARTA,2))
POS={'s1':(302,355,807),'s2':(200,197,534),'s3':(200,183,922),'s4':(200,512,559),'s5':(200,162,533)}
BG={n:(cv2.imread('bg/s1.png') if n=='s1' else cv2.resize(cv2.imread(f'bg/{n}.png'),(W,H),interpolation=cv2.INTER_LANCZOS4)) for n in POS}
# ---- текст
def font(px,op,wd,wg,q=4):
    f=ImageFont.truetype('/home/claude/fonts/tts.ttf',px*S*q);f.set_variation_by_axes([op,wd,wg,0]);return f
FC=font(25.66,28,105,490);Q=4
def width(s):return FC.getlength(s)/(S*Q)
def wrap(tx,mx=318):
    w=[t for t,_ in tx];n=1
    while 1:   # минимум строк, потом самая ровная разбивка
        bst=None
        def rec(i,k,acc):
            global _b
            if k==1:
                L=acc+[(i,len(w))];ws=[width(' '.join(w[a:b])) for a,b in L]
                if max(ws)<=mx:
                    s=max(ws)-min(ws)+sum(200 for a,b in L[:-1] if nz(w[b-1]) in('в','и','с','не','к','у','что','как','то','а','ты','из','—','для','кому','что','я','даже') )
                    if _b is None or s<_b[0]:_b=(s,L)
                return
            for j in range(i+1,len(w)-k+2):rec(j,k-1,acc+[(i,j)])
        globals()['_b']=None;rec(0,n,[])
        if _b:return _b[1]
        n+=1
def paste(fr,L):
    x,y,rgb,a=L;h,w=a.shape[:2];r=fr[y:y+h,x:x+w];fr[y:y+h,x:x+w]=(r*(1-a)+rgb*a+.5).astype(np.uint8)
def layer(items,x0,y0,w,h,plate=None):
    """items: (текст, x, base, font, stroke, 'l'|'m'), координаты 720"""
    im=Image.new('RGBA',(int(w*S*Q),int(h*S*Q)));d=ImageDraw.Draw(im);k=S*Q
    if plate:d.rounded_rectangle([(plate[0]-x0)*k,(plate[1]-y0)*k,(plate[2]-x0)*k,(plate[3]-y0)*k],14*k,fill=(0,0,0,255))
    for s,x,b,f,st,al in items:
        if st:d.text(((x-x0)*k,(b-y0)*k),s,font=f,fill=(0,0,0,255),stroke_width=int(st*k),stroke_fill=(0,0,0,255),anchor=al+'s')
    for s,x,b,f,st,al in items:d.text(((x-x0)*k,(b-y0)*k),s,font=f,fill=(255,255,255,255),anchor=al+'s')
    a=np.asarray(im.convert('RGBa').resize((int(w*S),int(h*S)),Image.LANCZOS)).astype(np.float32);al=a[...,3:]/255
    return int(x0*S),int(y0*S),np.where(al>0,a[...,2::-1]/np.maximum(al,1e-3),0).clip(0,255),al
STATE=[];mx=0
for k,p in enumerate(P):
    L=wrap(p);n=len(L);nxt=P[k+1][0][1] if k+1<len(P) else TOT
    for u in range(len(p)):
        it=[]
        for r,(a,b) in enumerate(L):
            full=' '.join(x for x,_ in p[a:b]);fw=width(full);mx=max(mx,fw);vis=' '.join(x for x,_ in p[a:min(b,u+1)])
            if u>=a:it.append((vis,360-fw/2,991.5+(r-(n-1)/2)*31.3,FC,2.1,'l'))
        t1=p[u+1][1] if u+1<len(p) else nxt
        STATE.append((p[u][1],t1,layer(it,150,925,420,130)))
print('4 строки:',[' '.join(x for x,_ in p) for p in P if len(wrap(p))>3]);print('титры: макс ширина',round(mx/7.2),'% кадра; строк',max(len(wrap(p)) for p in P))
def head(a,b):
    f=lambda s:font(s,20,100,500)
    z=47.0
    while f(z).getlength(a)/(S*Q)>634:z-=.25
    w=f(z).getlength(a)/(S*Q);print('заголовок',a,z,round(w))
    return layer([(a,360,297.5,f(z),0,'m'),(b,360,379,font(31.3,16,102,550),2.4,'m')],0,235,720,165,plate=(360-w/2-22,248,360+w/2+22,316))
HD=head('Стань сильным в маркетинге','(для чайников)');HK=head('Напиши слово «КАРТА»','(в комментариях)')
def draw(f,t):
    n=[s for x,s in SC if x<=t+1e-6][-1];fr=BG[n].copy();w,cx,by=POS[n];w*=S;k=w/720
    a,g=matte(f);hh=900;M=np.float32([[k,0,0],[0,k,-100*k]]);sz=(int(round(w)),int(round(hh*k)))
    a=cv2.resize(a[100:1000],sz,interpolation=cv2.INTER_AREA);g=cv2.resize((g.astype(np.float32)*1)[100:1000],sz,interpolation=cv2.INTER_AREA)
    x=int(round(cx*S-w/2));y=int(round(by*S))-sz[1];paste(fr,(x,y,g,a[...,None]))
    if t<T_HEAD-1e-6:paste(fr,HD)
    if t>=T_KARTA-1e-6:paste(fr,HK)
    clear=[x for x,_ in SC[1:]]
    for a0,b0,L in STATE:
        if a0<=t+1e-6<b0 and not any(a0<z<=t+1e-6 for z in clear):paste(fr,L)
    return fr
cap=cv2.VideoCapture('src.mp4')
if sys.argv[1]=='--still':
    for t in map(float,sys.argv[2].split(',')):
        cap.set(1,min(f30(inv(t)),len(G)-1));_,f=cap.read();cv2.imwrite(f'rf/st_{t}.png',draw(f,t))
    sys.exit()
cap.release()
# ---- звук
rd=lambda p,*x:np.frombuffer(sp.run(['ffmpeg','-v','error',*x,'-i',p,'-ac','2','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout,np.float32).reshape(-1,2).copy()
a=rd('src.mp4');A=[]
for s,e in segs:
    x=a[int(round(s*SR)):int(round(s*SR))+int(round((e-s)*SR))].copy();n=384;r=np.linspace(0,1,n)[:,None];x[:n]*=r;x[-n:]*=r[::-1];A.append(x)
v=np.concatenate(A);v=np.pad(v,((0,max(0,int(TOT*SR)-len(v))),(0,0)))[:int(TOT*SR)]
def wav(p,x):sp.run(['ffmpeg','-v','error','-y','-f','f32le','-ac','2','-ar',str(SR),'-i','-','-c:a','pcm_f32le',p],input=x.astype(np.float32).tobytes(),check=True)
def lufs(p):
    q=sp.run(['ffmpeg','-hide_banner','-nostats','-i',p,'-af','ebur128=framelog=quiet','-f','null','-'],capture_output=True,text=True).stderr;return float(q.split('I:')[1].split()[0])
wav('_v.wav',v)
# как tools/mix_fon.py (голос −18 LUFS, трек с 8-й секунды), но FON −1,0 вместо −2,1: Ахмед попросил в этом ролике громче обычного
sp.run(['ffmpeg','-v','error','-y','-i','_v.wav','-af',f"volume={-18-lufs('_v.wav'):.2f}dB,alimiter=limit=0.84:attack=3:release=60:level=false",'-ar',str(SR),'-c:a','pcm_f32le','voice.wav'],check=True)
v=rd('voice.wav')[:len(v)];FON=-1.2+20*np.log10(.85);h=2400  # −15% по просьбе Ахмеда

en=lambda x:20*np.log10(np.sqrt((x[:len(x)//h*h].reshape(-1,h*2)**2).mean(1))+1e-9)
sp.run(['ffmpeg','-v','error','-y','-ss','8','-i','/home/claude/reels-temp/kit/audio/willix-we-never-made-it.m4a','-af','equalizer=f=2100:t=q:w=0.7:g=-4','-ar',str(SR),'-ac','2','-c:a','pcm_f32le','_m.wav'],check=True);m=rd('_m.wav')[:len(v)].copy()  # место для голоса на частотах речи
e=en(v);loud=np.median(e[e>np.median(e)]);m*=10**((loud+FON-np.median(en(m)))/20)
# где голос тише — фон опускается вместе с ним (не больше 4,5 дБ), плавно
loc=np.array([np.median(np.sort(e[max(0,i-14):i+15])[-14:]) for i in range(len(e))]);g=np.clip(loc-loud+.4,-4.5,0)
w=np.hanning(33);w/=w.sum();g=np.convolve(np.pad(g,16,'edge'),w,'valid');g=np.interp(np.arange(len(m)),(np.arange(len(g))+.5)*h,g);g=g-2.5*np.interp(np.arange(len(m))/SR,[x-(64.4-TOT) for x in(39.9,40.4,41.6,42.1)],[0,1,1,0]);m*=(10**(g/20))[:,None]
fm=en(m);n=int(1.3*SR);m[-n:]*=(np.cos(np.linspace(0,np.pi,n))[:,None]+1)/2;m[:2400]*=np.linspace(0,1,2400)[:,None]
sp_=e>loud-14;print('фон к голосу %.1f дБ, в речи в среднем %.1f; приглушение макс %.1f дБ; доля речи, где фон громче голоса: %.0f%%'%(np.median(fm)-loud,np.median(fm[sp_])-np.median(e[sp_]),g.min(),100*(fm[sp_]>e[sp_]).mean()))
wav('_mix.wav',v+m);sp.run('ffmpeg -v error -y -i _mix.wav -af alimiter=limit=0.89:attack=3:release=60:level=disabled -ar 48000 aud.wav'.split(),check=True)
if sys.argv[1]=='--audio':sys.exit()

def part(j,k0,k1):
    cap=cv2.VideoCapture('src.mp4');want=[min(f30(inv(k/30)),len(G)-1) for k in range(k0,k1)];cap.set(1,want[0]);cur=want[0]-1;f=None
    enc=sp.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r','30','-i','-','-c:v','libx264','-threads','1','-crf','16','-preset','veryfast','-vf','scale=out_color_matrix=bt709','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-pix_fmt','yuv420p',f'_p{j}.mp4'],stdin=sp.PIPE)
    for k,w in zip(range(k0,k1),want):
        while cur<w:
            ok,z=cap.read()
            if not ok:break
            f=z;cur+=1
        enc.stdin.write(draw(f,k/30).tobytes())
    enc.stdin.close();enc.wait()
import multiprocessing as mp
cv2.setNumThreads(1);J4=4;E=[N*j//J4 for j in range(J4+1)]
pr=[mp.get_context('fork').Process(target=part,args=(j,E[j],E[j+1])) for j in range(J4)];[p.start() for p in pr];[p.join() for p in pr];assert all(p.exitcode==0 for p in pr)
open('_l.txt','w').write(''.join(f"file '_p{j}.mp4'\n" for j in range(J4)))
sp.run(['ffmpeg','-v','error','-y','-f','concat','-i','_l.txt','-i','aud.wav','-map','0:v','-map','1:a','-c:v','copy','-c:a','aac','-b:a','192k','-movflags','+faststart',sys.argv[1]],check=True);print('кадров',N)
