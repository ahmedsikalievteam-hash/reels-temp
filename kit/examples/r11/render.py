# «Лучшая структура короткого видео» (реф @iamhoniakader). usage: render.py pv t1 t2.. | render.py full out.mp4
import json,sys,subprocess,numpy as np,cv2
from PIL import Image,ImageDraw,ImageFont,ImageFilter
W,H,FPS=1080,1920,30; S=1.5
SEG=[(round(a*FPS),round(b*FPS)) for a,b in json.load(open('cuts.json'))['segs']]
FR=[f for a,b in SEG for f in range(a,b)]; N=len(FR)
def T(raw):               # время исходника -> время ролика
    f=raw*FPS;o=0
    for a,b in SEG:
        if f<a: return o/FPS
        if f<b: return (o+f-a)/FPS
        o+=b-a
    return o/FPS
words=json.load(open('g_raw.json'))
FIX={'чтоб':'чтобы','клиентам':'клиентом','все':'всё','еще':'ещё','теплых':'тёплых','ведет':'ведёт','берет':'берёт','дает':'даёт','карта':'КАРТА','один':'один'}
KEEP={40.26,40.24}
def fx(w):
    t=w['w']
    if t=='все' and abs(w['s']-40.26)<.1: return 'все'
    if t=='карту': return 'карту'
    return FIX.get(t,t)
SUB=[[T(w['s']),fx(w),w] for w in words if any(a/FPS-.05<=w['s']<b/FPS for a,b in SEG)]
# «из за» одним титром
out=[]
for s,t,w in SUB:
    if t=='за' and out and out[-1][1]=='из': out[-1][1]='из-за'; continue
    out.append([s,t,w['e']])
SUB=out
env=np.load('env.npy');FL=np.percentile(env,10)
FP='/home/claude/fonts/inter.ttf'
def font(px,wt):
    f=ImageFont.truetype(FP,round(px));f.set_variation_by_axes([14,wt]);return f
def tw(t,f): return f.getlength(t)
WHITE=(248,249,252);PUR=(132,141,235)
RED=((219,63,51),);YEL=((238,190,60),(214,166,48));BL1=((74,134,224),(48,104,200));BL2=((52,90,205),(42,68,180));GRN=((40,190,88),)
ROWS=[('Хук:',RED),('Обещание:',YEL),('Польза 1:',BL1),('Крючок 1:',None),('Польза 2:',BL2),('Крючок 2:',None),('Польза 3:',BL2),('Призыв:',GRN)]
ease=lambda x:1-(1-min(max(x,0),1))**3
def fade(t,a,b,fi=.18,fo=.25): return min(1,max(0,(t-a)/fi))*min(1,max(0,(b-t)/fo))
SS=2
def loop_icon(d,cx,cy,r,w,al):
    c=WHITE+(int(255*al),)
    d.arc([cx-r,cy-r,cx+r,cy+r],-22,238,fill=c,width=max(2,round(w)))
    a=np.radians(-30);x,y=cx+(r-w/2)*np.cos(a),cy+(r-w/2)*np.sin(a);k=r*.62
    d.polygon([(x-k*.95,y-k*.55),(x+k*.35,y-k*.75),(x+k*.15,y+k*.6)],fill=c)
def bars(d,x0,x1,cy,cols,g,al,h=5.4):
    h*=S*SS;gap=2.2*S*SS
    tot=len(cols)*h*(.86 if len(cols)>1 else 1)+(len(cols)-1)*gap;y=cy-tot/2
    for c in cols:
        hh=h*(.86 if len(cols)>1 else 1)
        if g>0.01: d.rounded_rectangle([x0,y,x0+max((x1-x0)*g,hh),y+hh],radius=hh/2.4,fill=c+(int(255*al),))
        y+=hh+gap
F_ROW=font(22.2*S*SS,680);F_LAB=font(18.4*S*SS,680);F_T=font(50.3*S*SS,720);F_BIG=font(63.3*S*SS,790);F_TY=font(22.7*S*SS,480);F_SUB=font(34.6*S,480);F_TL=font(12.4*S,450);F_TYS=font(20.5*S*SS,480);F_TY2=font(27*S*SS,480)
def text_c(d,cx,y,t,f,al,col=WHITE):   # центр по краске, y = базовая линия
    b=f.getbbox(t,anchor='ls');d.text((cx-(b[0]+b[2])/2,y),t,font=f,fill=col+(int(255*al),),anchor='ls')
def row(d,name,cols,cy,g,al,f=F_ROW,xl=290,x0=304,x1=588):
    k=S*SS;d.text((xl*k,cy+f.size*.36),name,font=f,fill=WHITE+(int(255*al),),anchor='rs')
    if cols: bars(d,x0*k,x1*k,cy,cols,g,al)
    elif g>0.3: loop_icon(d,(x0+18)*k,cy,10*k,2.4*k,al*min(1,(g-.3)*3))
def typed(d,lines,starts,ends,t,ytop,step,al,f=F_TY,left=None):
    # строки центрируются по полной ширине, буквы появляются по словам голоса; последние 4 — сиреневые
    for ln,(tx,a,b) in enumerate(zip(lines,starts,ends)):
        n=len(tx);k=int(np.clip((t-a)/max(b-a,.01),0,1)*n+1e-6)
        if k<=0: continue
        x=W*SS/2-tw(tx,f)/2 if left is None else left;y=ytop+ln*step
        tail=4 if t<b+.12 else 0;p=max(0,k-tail)
        d.text((x,y),tx[:p],font=f,fill=WHITE+(int(255*al),),anchor='ls')
        d.text((x+tw(tx[:p],f),y),tx[p:k],font=f,fill=PUR+(int(255*al),),anchor='ls')
# события (время исходника)
t0=[.62,1.24,1.96,2.80,3.40,4.24,4.88,5.68]; TL=[T(x) for x in t0]; TL[0]=0.0
LIST_END=T(7.55)
SEC=[('Хук',RED,10.40,13.45),('Обещание',YEL,13.70,18.46),('Польза 1',BL1,18.50,21.35),('Крючок 1',None,24.10,26.60)]
CLK=[t-.02 if t>.05 else 0 for t in TL]+[T(7.72),T(8.12)]+[T(10.32),T(13.72),T(18.5),T(24.1),T(46.74),T(47.62),T(48.46),T(52.84),T(72.45)]
def upper(t,A):
    """всё, что висит НА СТЕНЕ (за Ахмедом). A = верх кепки, px"""
    im=Image.new('RGBA',(W*SS,900*SS),(0,0,0,0));d=ImageDraw.Draw(im);k=S*SS;A=A*SS;hit=False
    P=41.3*k
    if t<LIST_END:
        s=ease((t-TL[6])/.35)+ease((t-TL[7])/.35);y0=A-272*SS
        for i,(n,c) in enumerate(ROWS):
            if t<TL[i]-.02: continue
            q=i-s;al=1 if q>=0 else max(0,1+q*.85) if q>-1 else max(0,.15*(2+q))
            al*=min(1,(t-TL[i]+.04)/.14)*fade(t,-1,LIST_END)
            row(d,n,c,y0+q*P,ease((t-TL[i])/.45),al)
        hit=True
    a,b=T(7.72),T(10.3)
    if a-.03<=t<b:
        text_c(d,W*SS/2,A-150*SS,'ЛУЧШАЯ',F_BIG,fade(t,a-.03,b,.1,.35))
        if t>=T(8.12)-.03: text_c(d,W*SS/2,A-150*SS+63.5*k,'СТРУКТУРА',F_BIG,fade(t,T(8.12)-.03,b,.1,.35))
    for n,c,a,b in SEC:
        a,b=T(a),T(b)
        if a<=t<b:
            al=fade(t,a,b);te=T(16.15) if n=='Обещание' else b
            if c: row(d,n+':',c,A-160*SS,ease((t-a)/.45),al,F_LAB,313,325,545)
            else: loop_icon(d,W*SS/2,A-172*SS,15.5*k,2.7*k,al)
            if t<te: text_c(d,W*SS/2,A-46*SS,n,F_T,fade(t,a+.05,te))
    a,b=T(16.2),T(18.46)
    if a<=t<b: typed(d,['человек понимает, зачем смотреть дальше'],[a],[T(17.05)],t,A-78*SS,0,fade(t,a,b))
    a,b=T(27.65),T(39.1)
    if a<=t<b:
        al=fade(t,a,b);L=['и это ещё не самое страшное.','а потом случилось то,','из-за чего я чуть всё не бросил.']
        yt=A-150*SS;st=31*k
        typed(d,L,[T(27.7),T(29.75),T(31.58)],[T(29.25),T(31.3),T(33.2)],t,yt,st,al)
        a2=T(35.5)
        if t>=a2:
            al2=al*min(1,(t-a2)/.12);mw=max(tw(x,F_TY) for x in L)/2+14*k;cx=W*SS/2
            d.rectangle([cx-mw,yt-32*k,cx+mw,yt+2*st+18*k],outline=WHITE+(int(255*al2),),width=round(2.6*k))
    a,b=T(41.4),T(47.45)
    if a<=t<b: typed(d,['сделать это два раза'],[a],[T(42.3)],t,A-90*SS,0,fade(t,a,b),F_TY2)
    a,b=T(46.74),T(52.75)
    if a<=t<b:
        al=fade(t,a,b)
        for i,(r,ts) in enumerate(zip(ROWS[4:7],(46.74,47.62,48.46))):
            if t>=T(ts): row(d,r[0],r[1],A-(170-i*44*1.5)*SS,ease((t-T(ts))/.45),al*min(1,(t-T(ts)+.03)/.14))
        typed(d,['польза + интерес, по очереди'],[T(50.3)],[T(51.3)],t,A-222*SS,0,al)
    a,b=T(52.84),T(63.9)
    if a<=t<b:
        al=fade(t,a,b);row(d,'Призыв:',GRN,A-160*SS,ease((t-a)/.45),al,F_LAB,313,325,545)
        e=T(59.4)
        if t<e: text_c(d,W*SS/2,A-46*SS,'Призыв',F_T,fade(t,a+.05,e))
        typed(d,['зритель → подписчик','→ клиент'],[T(60.0),T(61.95)],[T(61.5),T(62.5)],t,A-86*SS,36*k,al,F_TY2)
    a,b=T(63.95),T(70.0)
    if a<=t<b:
        al=fade(t,a,b)
        for i,(n,c) in enumerate(ROWS): row(d,n,c,A-(424-i*38.7*1.5)*SS,ease((t-a-i*.05)/.4),al*min(1,max(0,(t-a-i*.05)/.12)))
    a=T(72.42)
    if t>=a:
        text_c(d,W*SS/2,A-84*SS,'«КАРТА»',F_T,min(1,(t-a)/.12))
        typed(d,['бесплатная карта дохода'],[T(74.39)],[T(75.5)],t,A-34*SS,0,1,F_TYS)
    return im.resize((W,900),Image.LANCZOS)
YS,YL=1632,1688
def soft(txtfn,box,blur=5,op=.5):
    m=Image.new('L',box,0);txtfn(ImageDraw.Draw(m));sh=m.filter(ImageFilter.GaussianBlur(blur))
    a=np.asarray(m,np.float32)/255;s=np.asarray(sh,np.float32)/255
    s=np.minimum(1,np.roll(s,2,0)*1.4)*op
    al=a+s*(1-a);col=np.where(al>0,a/np.maximum(al,1e-4),0)
    return al,col
_sub={}
def sub_layer(t):
    if t not in _sub:
        b=F_SUB.getbbox(t,anchor='ls');_sub[t]=soft(lambda d:d.text((W/2-(b[0]+b[2])/2,60),t,font=F_SUB,fill=255,anchor='ls'),(W,90))
    return _sub[t]
TLN=[('хук',10.40),('обещание',13.72),('польза 1',18.5),('крючок 1',24.1),('польза 2',46.74),('крючок 2',47.62),('польза 3',48.46),('призыв',52.84)]
_tl={}
def tl_layer(t):
    n=sum(t>=T(x) for _,x in TLN)
    if n not in _tl:
        def f(d):
            d.rounded_rectangle([120,8,961,11],2,fill=255)
            for i in range(n):
                cx=(100+i*74.3)*S
                if 'крючок' in TLN[i][0]: d.ellipse([cx-10,11,cx+10,31],outline=255,width=4)
                else: d.rounded_rectangle([cx-37,17,cx+37,24],3,fill=255)
                d.text((cx,56),TLN[i][0],font=F_TL,fill=235,anchor='ms')
        _tl[n]=soft(f,(W,72),4,.45)
    return _tl[n]
def over(img,y,L,al=1):
    a,c=L;h=a.shape[0];r=img[y:y+h].astype(np.float32);A=(a*al)[...,None];img[y:y+h]=(r*(1-A)+c[...,None]*250*A+.5).astype(np.uint8)
yy=np.arange(H);u=np.clip((yy-470)/(1560-470),0,1);u=u*u*(3-2*u)
K=(.15+(.80-.15)*u).astype(np.float32);KM=np.repeat(np.repeat((K*255+.5).astype(np.uint8)[:,None,None],W,1),3,2)
KM=cv2.add(KM,np.zeros_like(KM))
HAND=np.load('hand.npy',mmap_mode='r') if __import__('os').path.exists('hand.npy') else None
def compose(src,a,t,cap,fi=None):
    if fi is not None and HAND is not None and HAND[fi].any():
        a=a.copy();a[480:1640,:380]=cv2.max(a[480:1640,:380],cv2.resize(np.asarray(HAND[fi]),(380,1160),interpolation=cv2.INTER_LINEAR))
    a=cv2.erode(a,np.ones((3,3),np.uint8));a=cv2.blur(a,(3,3))
    bg=cv2.multiply(src,KM,scale=1/255)
    ov=np.asarray(upper(t,cap));oa=ov[...,3:]
    if oa.any():
        r=bg[:900].astype(np.float32);q=oa.astype(np.float32)/255;bg[:900]=(r*(1-q)+ov[...,:3]*q+.5).astype(np.uint8)
    a3=cv2.merge([a]*3)
    im=cv2.add(cv2.multiply(src,a3,scale=1/255),cv2.multiply(bg,255-a3,scale=1/255))
    if T(10.35)<=t<T(63.9): over(im,YL-9,tl_layer(t),fade(t,T(10.35),T(63.9)))
    cur=None
    for i,(s,x,e) in enumerate(SUB):
        if t>=s-.005: cur=i
    if cur is not None:
        s,x,e=SUB[cur]
        if t<T(e)+.45: over(im,YS-60,sub_layer(x))
    return im
def caps(mat):   # верх кепки по маске, сглажено
    c=cv2.VideoCapture(mat);v=[]
    while True:
        ok,f=c.read()
        if not ok: break
        g=f[:,300:760,0]>128;r=np.where(g.sum(1)>60)[0];v.append(r[0] if len(r) else 800)
    return np.array(v,float)
if __name__=='__main__':
    import os
    if os.path.exists('caps.npy'): cv=np.load('caps.npy')
    else: cv=caps('matte.mp4'); np.save('caps.npy',cv)
    c=np.array([cv[min(f,len(cv)-1)] for f in FR])
    from scipy.ndimage import gaussian_filter1d,minimum_filter1d
    CAP=gaussian_filter1d(c,22,mode='nearest')
    bd=[0]+[k for k in range(1,N) if FR[k]!=FR[k-1]+1 and abs(np.median(c[k:k+8])-np.median(c[k-8:k]))>25]+[N]
    for p,q in zip(bd,bd[1:]): CAP[p:q]=gaussian_filter1d(c[p:q],22,mode='nearest')
    print('разрывы',[round(k/FPS,2) for k in bd])
    json.dump([{"t":round(s,3),"text":x} for s,x,e in SUB],open('subs.json','w'),ensure_ascii=False)
    json.dump({"dur":N/FPS,"clicks":CLK},open('sfx.json','w'))
    if sys.argv[1]=='pv':
        o=[]
        vs,vm=cv2.VideoCapture('raw.mp4'),cv2.VideoCapture('matte.mp4')
        for x in sys.argv[2:]:
            i=min(round(float(x)*FPS),N-1);vs.set(1,FR[i]);vm.set(1,FR[i]);s=vs.read()[1][...,::-1].copy();m=vm.read()[1][...,0]
            im=compose(s,m,i/FPS,CAP[i],FR[i]);cv2.imwrite(f'pv_{x}.png',im[...,::-1]);o.append(cv2.resize(im,(540,960),interpolation=cv2.INTER_AREA))
        r=[np.hstack(o[j:j+4]+[np.zeros((960,540,3),np.uint8)]*(4-len(o[j:j+4]))) for j in range(0,len(o),4)]
        cv2.imwrite('pv.jpg',np.vstack(r)[...,::-1]);sys.exit()
    out=sys.argv[2]
    D=lambda f,p,c:subprocess.Popen(['ffmpeg','-v','error','-i',f,'-f','rawvideo','-pix_fmt',p,'-'],stdout=subprocess.PIPE,bufsize=W*H*3)
    ps,pm=D('raw.mp4','rgb24',3),D('matte.mp4','gray',1);rd=-1
    w=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','30','-i','-','-i','mix.wav','-c:v','libx264','-preset','medium','-crf','19','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-vf','scale=out_color_matrix=bt709','-c:a','aac','-b:a','256k','-shortest','-movflags','+faststart',out],stdin=subprocess.PIPE)
    for i,f in enumerate(FR):
        while rd<f: s=ps.stdout.read(W*H*3);m=pm.stdout.read(W*H);rd+=1
        w.stdin.write(compose(np.frombuffer(s,np.uint8).reshape(H,W,3),np.frombuffer(m,np.uint8).reshape(H,W),i/FPS,CAP[i],FR[i]).tobytes())
        if i%200==0: print(i,N,flush=True)
    w.stdin.close();w.wait()
