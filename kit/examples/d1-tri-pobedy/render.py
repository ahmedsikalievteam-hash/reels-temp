import json,subprocess,cv2,numpy as np,sys
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0,"/home/claude/reels-temp/tools")
from sub_miter import render_sub
cv2.setNumThreads(1)
W,H=1080,1920;FT="/home/claude/edit/d1/tiktok600-cv05.ttf"  # TikTok Sans 600 с цифрой 3 как у автора (cv05)
PL=json.load(open('plan.json'));segs=PL['segs'];words=PL['words'];TOT=sum(b-a for a,b in segs)
def at(w,n=1):
    k=[x['t'] for x in words if x['w'].lower().strip('.,—')==w][n-1];return max(0,int(round(k*30))-1)
T1,T2,T3="1. Победа для тела","2. Победа для головы","3. Победа для души"
# (кадр ролика, фон, x0, низ, заголовок) — позиции автора в 720-пространстве; низ в 3/4 = 772, чтобы заголовок лежал на волосах, а не на лице
SC=[(0,0,180,960,"plate"),(at('тебе'),0,186,991,"plate"),(at('первая'),1,291,1088,T1),(at('главное'),2,294,1130,T1),(at('вторая'),3,82,772,T2),(at('попиши'),3,60,772,T2),
    (at('тело'),4,67,772,T2),(at('вот',2),4,37,772,T2),(at('и',3),5,88,949,T3),(at('благодарность'),6,98,1146,T3),(at('доброе'),6,60,1133,T3),(at('так'),7,300,1139,T3),(at('делай'),8,70,1108,"Все 3 = другая жизнь")]
if __name__=="__main__": print([(round(a/30,2),b) for a,b,*_ in SC])
assert all(a[0]<b[0] for a,b in zip(SC,SC[1:]))
BG=[cv2.imread(f'B{i:02d}.png') for i in range(9)]
st=json.load(open('style.json'))
def title(t):
    if t=="plate":
        im,ws=render_sub(FT,["Секрет этой жизни."],W,H,size=st['ps']*1.5,track=st['pt']*1.5,stroke=0.01,bases=[st['pb']*1.5],join='round',SS=3)
        a=np.array(im)[...,3].astype(np.float32)/255;cols=np.where(a.max(0)>.5)[0];x0,x1=cols[0],cols[-1]+1
        S=4;p=np.zeros((H*1,W),np.float32);X0,X1=x0-st['px']*1.5,x1+st['px']*1.5;Y0,Y1=st['py0']*1.5,st['py1']*1.5;r=st['pr']*1.5
        yy,xx=np.mgrid[0:H,0:W].astype(np.float32)+.5;dx=np.maximum(np.maximum(X0+r-xx,xx-(X1-r)),0);dy=np.maximum(np.maximum(Y0+r-yy,yy-(Y1-r)),0);p=np.clip(r-np.hypot(dx,dy)+.5,0,1)
        return (255*(1-a))[...,None].repeat(3,2),np.maximum(p,0)[...,None],(X1-X0)/1.5
    im,ws=render_sub(FT,[t],W,H,size=st['ts']*1.5,track=st['tt']*1.5,stroke=st['to']*1.5,bases=[st['tb']*1.5],join='round',SS=3)
    a=np.array(im).astype(np.float32);return a[...,:3],a[...,3:]/255,ws[0]/1.5
TL={}
for s in SC:
    if s[4] not in TL:
        c,a,w=title(s[4]);ys=np.where(a[...,0].max(1)>0)[0];y=slice(ys[0],ys[-1]+1);TL[s[4]]=(y,c[y],a[y]);
        if __name__=="__main__":print(s[4],'ширина',round(w))
M=np.load('raw_masks.npy',mmap_mode='r')
SH=1600;K=.5;RW,RH=540,800
def frame(n,src,fi):
    s=[x for x in SC if x[0]<=n][-1];fr=BG[s[1]].copy()
    m=cv2.resize(np.asarray(M[min(fi,len(M)-1)]),(1080,1920)).astype(np.float32)/255
    m=np.clip((cv2.GaussianBlur(m,(0,0),1.2)-.5)/.25,0,1)[:SH]
    m=m.copy();src=src.copy()
    # одна связная фигура без дырок: летающие волоски и просветы на макушке убрать
    kc,_=cv2.findContours((m>.35).astype(np.uint8),cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE);big=max(kc,key=cv2.contourArea)
    fl=np.zeros(m.shape,np.uint8);cv2.drawContours(fl,[big],-1,1,-1);inn=cv2.erode(fl,np.ones((7,7),np.uint8));m=np.where(inn>0,1,m*cv2.dilate(fl,np.ones((3,3),np.uint8))).astype(np.float32)
    # левая кромка капюшона: тёплые пиксели стены (красный заметно выше синего) убрать
    band=cv2.erode((m[:1130]>.5).astype(np.uint8),np.ones((1,61),np.uint8))==0
    s3=cv2.GaussianBlur(src[:1130],(0,0),1).astype(np.float32);warm=np.clip((s3[...,2]-s3[...,0]-22)/14,0,1)*np.clip((s3.mean(2)-105)/20,0,1)
    z=np.zeros_like(warm);z[330:,:470]=1;lum=s3.mean(2);wal=np.zeros_like(warm);tp=src[:345].astype(np.float32);tl=cv2.GaussianBlur(tp.mean(2),(0,0),1)[...,None];fd=np.clip((345-np.arange(345))/60,0,1)[:,None,None];src[:345]=(tp*(1-fd+fd*np.minimum(1,(62+(tl-62)*.18)/np.maximum(tl,1)))).astype(np.uint8)
    k=np.maximum(warm*z,wal)*band;m[:1130]*=1-cv2.GaussianBlur(cv2.dilate(k,np.ones((3,3))),(0,0),1.2)
    # правое плечо: ровная кривая до края кадра
    X=np.arange(905,1040);cols=m[1060:1260,905:1040]>.5;Y=1060+np.where(cols.any(0),cols.argmax(0),0);ok=cols.any(0)&(Y>1062)
    if ok.sum()>60:
        c=np.polyfit(X[ok],Y[ok],2);r=Y-np.polyval(c,X);ok&=abs(r)<8
        if ok.sum()>50:c=np.polyfit(X[ok],Y[ok],2)
        xs=np.arange(985,1080);yc=np.maximum(np.polyval(c,xs),0);t=np.clip((xs-985)/30,0,1)[None]
        yy=np.arange(1040,1300)[:,None];cur=np.clip(yy-yc[None]+.5,0,1);m[1040:1300,985:1080]=m[1040:1300,985:1080]*(1-t)+cur*t
    q=src[1060:1330,900:].astype(np.float32);l=q.mean(2,keepdims=True);src[1060:1330,900:]=(q*np.minimum(1,(150+(l-150)*.3)/np.maximum(l,1))).astype(np.uint8)
    im=cv2.resize(src[:SH],(RW,RH),interpolation=cv2.INTER_AREA).astype(np.float32);a=cv2.resize(m,(RW,RH),interpolation=cv2.INTER_AREA)[...,None]
    x=int(s[2]*1.5);yb=int(s[3]*1.5);y=yb-RH;oy=max(0,-y);y=max(0,y)
    reg=fr[y:yb,x:x+RW].astype(np.float32);fr[y:yb,x:x+RW]=(reg*(1-a[oy:])+im[oy:]*a[oy:]+.5).astype(np.uint8)
    yy,c,al=TL[s[4]];fr[yy]=(fr[yy]*(1-al)+c*al+.5).astype(np.uint8);return fr
def srcmap():
    o=0
    for a,b in segs:
        for f in range(a,b):yield o,f;o+=1
if __name__=="__main__":
    cap=cv2.VideoCapture('src.mov')
    if sys.argv[1]=="still":
        mp=dict(srcmap())
        for t in sys.argv[2].split(','):
            n=int(float(t)*30);cap.set(1,mp[n]);_,x=cap.read();cv2.imwrite(f'rf/s_{t}.png',frame(n,x,mp[n]))
        sys.exit()
    enc=subprocess.Popen(f"ffmpeg -v error -y -f rawvideo -pix_fmt bgr24 -s {W}x{H} -r 30 -i - -i mix.wav -vf scale=out_color_matrix=bt709:out_range=tv -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:v libx264 -crf 17 -preset veryfast -pix_fmt yuv420p -c:a aac -b:a 192k -movflags +faststart {sys.argv[1]}".split(),stdin=subprocess.PIPE)
    want={f:o for o,f in srcmap()};fi=-1;ex=ThreadPoolExecutor(4);q=[]
    while True:
        ok,x=cap.read();fi+=1
        if not ok or fi>max(want):break
        if fi in want:q.append(ex.submit(frame,want[fi],x,fi))
        while len(q)>12:enc.stdin.write(q.pop(0).result().tobytes())
    for r in q:enc.stdin.write(r.result().tobytes())
    enc.stdin.close();enc.wait();print('ok',TOT,TOT/30)
    json.dump([{"t":round(a/30,3),"text":t} for a,_,_,_,t in SC],open('scenes.json','w'),ensure_ascii=False)
