import json,subprocess,sys,cv2,numpy as np
from concurrent.futures import ThreadPoolExecutor
from PIL import Image
sys.path.insert(0,"/home/claude/reels-temp/tools")
from sub_miter import render_sub
import thumbs
cv2.setNumThreads(1);W,H,K=1080,1920,1.5
PL=json.load(open('plan.json'));segs=PL['segs'];wd=PL['words'];SEC=[0]+PL['sec'];N=sum(b-a for a,b in segs)
import re
nz=lambda w:re.sub(r'[^а-яё0-9]','',w.lower())
TXT="""Хочешь, чтобы люди|смотрели тебя|постоянно?|Снимай день|из жизни,|свою рубрику,|серию про|свой путь|и красивые|киношные ролики
Хочешь, чтобы люди|сами приводили|тебе подписчиков?|Острые мнения,|реакции,|новости|и разговорные|ролики в формате|подкаста
Хочешь, чтобы|про конкурентов|забыли|и видели|только тебя?|Острые мнения,|своя рубрика,|разборы|твоего метода,|день из жизни|и истории
А хочешь, чтобы|человеку казалось,|что твой продукт|сделан лично|для него?|Показывай продукт|глазами клиента,|отвечай|на возражения,|показывай результаты|клиентов,|делай ответы|на вопросы|и сценки
Если же контент|у тебя есть,|а денег нет,|сначала разберись,|какую задачу|он вообще|должен решать.|Напиши|слово «КАРТА»|в комментариях,|я скину|бесплатную|Карту дохода,|которая поможет|решить твой вопрос"""
CH=[];i=0
for ph in TXT.replace('\n','|').split('|'):
    ws=ph.split();got=[nz(w['w']) for w in wd[i:i+len(ws)]];ex=[nz(x) for x in ws]
    assert all(a==b or (b,a)==('снимай','снимая') for a,b in zip(got,ex)),(got,ex)
    CH.append((max(0,int(round(wd[i]['t']*30))),ph));i+=len(ws)
assert i==len(wd),(i,len(wd))
SF=[int(round(s*30)) for s in SEC]
b=0;CUT=[]
for x,y in segs:b+=y-x;CUT.append(b)
# смена секции (крупность, плашка) — ровно на склейке перед фразой
SF=[0]+[max(c for c in CUT if c<=f+2) for f in SF[1:]]
def tw(word,sec,nth=1):
    lo=SEC[sec];hi=SEC[sec+1] if sec<4 else 99
    return max(0,int(round([w['t'] for w in wd if lo-.05<=w['t']<hi-.05 and nz(w['w'])==word][nth-1]*30)))
TH=[[('day','день'),('rub','свою'),('path','серию'),('kino','красивые')],[('op','острые'),('react','реакции'),('news','новости'),('pod','разговорные')],
    [('op','острые'),('rub','своя'),('method','разборы'),('day','день'),('story','истории')],[('pov','глазами'),('obj','отвечай'),('res','результаты'),('qa','ответы'),('skit','и')]]
PLATE=["ЗАЛИПАТЕЛЬНЫЙ КОНТЕНТ","ВИРУСНЫЙ КОНТЕНТ","ОТЛИЧАЮЩИЙ КОНТЕНТ","ПРОДАЮЩИЙ КОНТЕНТ"]
Z=[1.0,1.1,1.045,1.1,1.0];Y0=[0,72,38,74,0]
st=json.load(open('style.json'))
def rr(x0,y0,x1,y1,r):
    yy,xx=np.mgrid[0:H,0:W].astype(np.float32)+.5;dx=np.maximum(np.maximum(x0+r-xx,xx-(x1-r)),0);dy=np.maximum(np.maximum(y0+r-yy,yy-(y1-r)),0);return np.clip(r-np.hypot(dx,dy)+.5,0,1)
def sub(t):
    OY=int(st['sb']*K)-90;im,ws=render_sub('geologica-700.ttf',[t],W,140,size=st['ss']*K,track=st['st']*K,stroke=st['so']*K,bases=[st['sb']*K-OY],join='round',SS=3)
    a=np.array(im);ys=np.where(a[...,3].max(1)>0)[0];y=slice(ys[0],ys[-1]+1);return slice(OY+ys[0],OY+ys[-1]+1),a[y,:,:3].astype(np.float32),a[y,:,3:].astype(np.float32)/255,ws[0]/K
def plate(t):
    s=st['ps']
    for _ in range(9):
        im,ws=render_sub('sofia-sans-extra-condensed-%d.ttf'%st['pw'],[t],W,H,size=s*K,track=st['pt']*K,stroke=.01,bases=[st['pb']*K],join='round',SS=3)
        if ws[0]/K<=526:break
        s*=.98
    a=np.array(im)[...,3].astype(np.float32)/255;c=np.where(a.max(0)>.5)[0];p=rr(c[0]-st['px']*K,st['py0']*K,c[-1]+1+st['px']*K,st['py1']*K,st['pr']*K)[...,None]
    y=slice(int(st['py0']*K)-3,int(st['py1']*K)+4);return y,((1-a)*255)[...,None].repeat(3,2)[y],p[y],(c[-1]-c[0])/K,s
SUB={t:sub(t) for _,t in CH};PLT=[plate(t) for t in PLATE]
TW,THh=225,386
IMG={k:cv2.cvtColor(cv2.resize(np.asarray(v),(TW,THh),interpolation=cv2.INTER_AREA),4) for k,v in thumbs.T.items()}
LAY=[]
for s,L in enumerate(TH):
    n=len(L);step=124 if n==4 else 107;x0=360-(step*(n-1)+150)/2
    LAY.append([(k,tw(w,s),int(round((x0+step*j)*K))) for j,(k,w) in enumerate(L)])
if __name__=="__main__":
    print('секции',[round(x/30,2) for x in SF],'макс титр',max((round(v[3]),t) for t,v in SUB.items()));print('плашки',[(round(p[3]),round(p[4],1)) for p in PLT]);print([[(k,round(f/30,2),x) for k,f,x in l] for l in LAY])
def frame(n,x):
    s=max(i for i,f in enumerate(SF) if f<=n);z=Z[s];sw,sh=720/z,1280/z;cx=st['cx'];x0=np.clip(cx-sw/2,0,720-sw);y0=min(Y0[s],1280-sh)
    M=np.float32([[z*K,0,-x0*z*K],[0,z*K,-y0*z*K]]);fr=cv2.warpAffine(x,M,(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
    if s<4:
        for k,f,xx in LAY[s]:
            if n>=f:y=int(867*K);fr[y:y+THh,xx:xx+TW]=IMG[k]
        y,c,a=PLT[s][:3];fr[y]=(fr[y]*(1-a)+c*a+.5).astype(np.uint8)
    t=[c for c in CH if c[0]<=n]
    if t:y,c,a,_=SUB[t[-1][1]];fr[y]=(fr[y]*(1-a)+c*a+.5).astype(np.uint8)
    return fr
def srcmap():
    o=0
    for a,b in segs:
        for f in range(a,b):yield o,f;o+=1
if __name__=="__main__":
    cap=cv2.VideoCapture('src.mp4')
    if sys.argv[1]=="still":
        mp=dict(srcmap())
        for t in sys.argv[2].split(','):
            n=int(float(t)*30);cap.set(1,mp[n]);cv2.imwrite(f'rf/s_{t}.png',frame(n,cap.read()[1]))
        sys.exit()
    enc=subprocess.Popen(f"ffmpeg -v error -y -f rawvideo -pix_fmt bgr24 -s {W}x{H} -r 30 -i - -i mix.wav -vf scale=out_color_matrix=bt709:out_range=tv -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:v libx264 -crf 17 -preset veryfast -pix_fmt yuv420p -c:a aac -b:a 192k -movflags +faststart {sys.argv[1]}".split(),stdin=subprocess.PIPE)
    want={f:o for o,f in srcmap()};fi=-1;ex=ThreadPoolExecutor(4);q=[]
    while True:
        ok,x=cap.read();fi+=1
        if not ok or fi>max(want):break
        if fi in want:q.append(ex.submit(frame,want[fi],x))
        while len(q)>12:enc.stdin.write(q.pop(0).result().tobytes())
    for r in q:enc.stdin.write(r.result().tobytes())
    enc.stdin.close();enc.wait();json.dump([{"t":round(f/30,3),"text":t} for f,t in CH],open('subs.json','w'),ensure_ascii=False,indent=0);print('ok',N,N/30)
