import json,subprocess as sp,numpy as np,cv2,sys
from PIL import Image,ImageDraw,ImageFont
W,H,FPS,SR=1080,1920,30,48000
f30=lambda t:round(t*30)
# тишина [конец голоса, начало голоса, сколько паузы оставить]
SIL=[(3.76,4.65,.54),(8.38,9.22,.32),(13.78,14.50,.30),(15.89,16.86,.34),(17.87,18.58,.26),(19.60,20.34,.30),(22.41,22.90,.24),(24.76,27.97,.28)]
# место реза внутри тишины — там, где кадры до и после похожи (меньше дёрг картинки)
_c=cv2.VideoCapture('src.mp4');G=[]
while 1:
    ok,f=_c.read()
    if not ok:break
    G.append(cv2.GaussianBlur(cv2.resize(f,(90,160),interpolation=3),(0,0),1).astype(np.float32))
def best(a,b,k):
    n=f30(k);r=[]
    for i in range(int(np.ceil((a+.10)*30)),int((b-.07)*30)+1):
        for ex in(-1,0,1):
            pre=n+ex-(i-a*30);j=int(round(b*30-pre))
            if pre/30<.07 or j<=i or j>=len(G):continue
            r.append((abs(G[i-1]-G[j]).mean()+abs(ex)*.3,i,j))
    return min(r)
segs=[];c=f30(.47)
for a,b,k in SIL:
    d,i,j=best(a,b,k);print(f'рез {a}: скачок {d:.1f}, пауза {(i/30-a)+(b-j/30):.2f}');segs.append((c,i));c=j
segs.append((c,f30(30.60)))
json.dump([(a/30,b/30) for a,b in segs],open('cuts.json','w'))
def tm(t):
    o=0
    for a,b in segs:
        if t<a/30:return o/30
        if t<=b/30:return o/30+t-a/30
        o+=b-a
    return o/30
TOT=sum(b-a for a,b in segs)/30;print('итог',round(TOT,2),[round((b-a)/30,2) for a,b in segs])
# ---- звук
rd=lambda p,*x:np.frombuffer(sp.run(['ffmpeg','-v','error',*x,'-i',p,'-ac','2','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout,np.float32).reshape(-1,2).copy()
a=rd('src.mp4');P=[]
for s,e in segs:
    x=a[s*1600:e*1600].copy();x=np.pad(x,((0,(e-s)*1600-len(x)),(0,0)));r=np.linspace(0,1,576)[:,None];x[:576]*=r;x[-576:]*=r[::-1];P.append(x)
v=np.concatenate(P)
def wav(p,x):
    sp.run(['ffmpeg','-v','error','-y','-f','f32le','-ac','2','-ar',str(SR),'-i','-','-c:a','pcm_f32le',p],input=x.astype(np.float32).tobytes(),check=True)
def lufs(p):
    q=sp.run(['ffmpeg','-hide_banner','-i',p,'-af','ebur128','-f','null','-'],capture_output=True,text=True).stderr;return float(q.split('Integrated loudness')[1].split('I:')[1].split()[0])
wav('_v.wav',v);g=10**((-16.3-lufs('_v.wav'))/20);v*=g;pk=int(np.abs(v[int(.4*SR):int(1.0*SR)]).max(1).argmax())/SR+.4;tv=np.arange(len(v))/SR;v*=(10**(-2.5*np.interp(tv,[pk-.13,pk-.03,pk+.1,pk+.2],[0,1,1,0])/20))[:,None]  # пик слова в хуке
print('пик хука',round(pk,2),'голос +',round(20*np.log10(g),1),'дБ, пик',abs(v).max())
def med(x):
    m=x.mean(1);n=len(m)//4800;r=20*np.log10(np.sqrt((m[:n*4800].reshape(n,4800)**2).mean(1))+1e-9);return np.median(r[r>r.max()-20])
m=rd('/home/claude/reels-temp/kit/audio/willix-we-never-made-it.m4a','-ss','8','-t',str(TOT+1))[:len(v)]
mg=med(v)-4.5-med(m);m*=10**(mg/20);n=int(1.3*SR);m[-n:]*=(np.cos(np.linspace(0,np.pi,n))[:,None]+1)/2;m[:480]*=np.linspace(0,1,480)[:,None]
tt=np.arange(len(m))/SR;m*=(10**(-3*np.interp(tt,[12.4,12.8,14.05,14.45],[0,1,1,0])/20))[:,None]  # тихая фраза «у него выключена камера»: фон −3 дБ
print('музыка',round(mg,1),'дБ; медианы',round(med(v),1),round(med(m),1))
wav('voice.wav',v);wav('_mix.wav',v+m);sp.run('ffmpeg -v error -y -i _mix.wav -af alimiter=limit=0.89:attack=3:release=60:level=disabled -ar 48000 aud.wav'.split(),check=True)
# ---- титры
C=[(.44,'Если ты хочешь'),(1.04,'зарабатывать'),(1.52,'в социальных сетях,'),(2.32,'набей себе это на лбу'),(4.60,'Ты не выступаешь'),(5.44,'перед какой-то толпой,'),(6.68,'ты не вещаешь'),(7.40,'на огромную аудиторию'),(9.16,'Ты на бесконечном'),(10.16,'видеозвонке,'),(11.40,'один на один'),(12.56,'со своим клиентом'),(14.44,'Просто у него'),(15.12,'выключена камера'),(16.80,'Когда ты это поймёшь,'),(18.52,'пойдут деньги'),(20.28,'Но если твой блог'),(21.20,'пока не приносит'),(21.92,'тебе денег,'),(22.84,'напиши слово «КАРТА»'),(24.08,'в комментарии,'),(27.96,'я скину тебе'),(28.56,'бесплатную диагностику,'),(29.56,'которая тебе поможет')]
env=np.load('env.npy');TH=np.percentile(env,10)+20
def on(t):
    k=int(t*100)
    if env[max(0,k-6):k+1].max()>TH and env[k:k+4].min()>TH:return t
    for q in range(max(0,k-5),k+35):
        if env[q]>TH:return q/100
    return t
ON=[tm(on(t)) for t,_ in C];ON[0]=0
json.dump([{'t':round(t,3),'text':s} for t,(_,s) in zip(ON,C)],open('subs.json','w'),ensure_ascii=False)
F=ImageFont.truetype('/home/claude/fonts/rubik600.ttf',29.14*1.5*4);BASE=352*1.5
def lay(s):
    im=Image.new('L',(W*4,120*4));ImageDraw.Draw(im).text((W*2,75*4),s,font=F,fill=255,anchor='ms')
    x=np.asarray(im);q=np.where(x.any(0))[0];x=np.roll(x,W*2-(q[0]+q[-1]+1)//2,1);w=(q[-1]-q[0])/4
    o=cv2.dilate(x,cv2.getStructuringElement(2,(17,17)))
    dn=lambda z:cv2.resize(z,(W,120),interpolation=3).astype(np.float32)/255
    t=dn(x);k=np.maximum(cv2.GaussianBlur(dn(o),(0,0),.9)*.9,np.clip(cv2.GaussianBlur(dn(o),(0,0),7)*.75,0,.45))  # стена светлая: обводка плотнее + мягкая тень
    return t[...,None],k[...,None],w
OFF=list(np.cumsum([b-a for a,b in segs])[:-1]/30)  # титр гаснет ровно на склейке
L=[lay(s) for _,s in C];OFF=[x for x in OFF if min([q for q in ON if q>=x-.02]+[99])-x>=.25]  # короче 0,25 с не гасим: мигает
print('ширина макс',round(max(l[2] for l in L)/W*100),'% кадра')
Y=int(BASE-75)
def draw(f,t):
    i=max(k for k,x in enumerate(ON) if x<=t+1e-6) if t>=ON[0] else None
    if i is not None and any(ON[i]<x<=t+1e-6 for x in OFF):i=None
    f=cv2.resize(f,(W,H),interpolation=cv2.INTER_LANCZOS4)
    if i is not None:
        T,K,_=L[i];r=f[Y:Y+120].astype(np.float32);r=r*(1-K);f[Y:Y+120]=(r*(1-T)+255*T).astype(np.uint8)
    return f
cap=cv2.VideoCapture('src.mp4');keep={}
if sys.argv[1]=='--still':
    al=[x for a,b in segs for x in range(a,b)]
    for t in map(float,sys.argv[2].split(',')):
        cap.set(1,al[int(t*30)]);_,f=cap.read();cv2.imwrite(f'rf/st_{t}.png',draw(f,t))
    sys.exit()
enc=sp.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r','30','-i','-','-i','aud.wav','-c:v','libx264','-crf','17','-preset','veryfast','-vf','scale=out_color_matrix=bt709','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-movflags','+faststart',sys.argv[1]],stdin=sp.PIPE)
S={x for a,b in segs for x in range(a,b)};n=0;i=0
while 1:
    ok,f=cap.read()
    if not ok:break
    if i in S:enc.stdin.write(draw(f,n/30).tobytes());n+=1
    i+=1
enc.stdin.close();enc.wait();print('кадров',n,'ждали',len(S))
