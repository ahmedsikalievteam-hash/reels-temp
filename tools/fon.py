# Его комната как снята? Губы под голос? Проверяет машина, а не монтажёр. usage: fon.py исходник.mov готовый.mp4 [отчёт.json]   Код 1 = фон изменён или губы мимо.
# Как: кусок голоса из готового ролика ищется в исходнике → тот же кадр исходника ложится на готовый → один общий цвет на весь кадр должен объяснить всю картинку.
# Подменённая, затемнённая или нарисованная стена одним цветом не объясняется. Вставки и чужие экраны пропускаются сами (в них нет кадра исходника).
import sys,json,subprocess,cv2,numpy as np
SR=8000
def au(f):
    b=subprocess.run(["ffmpeg","-v","error","-i",f,"-map","0:a:0","-ac","1","-ar",str(SR),"-af","aresample=async=1:first_pts=0,highpass=f=300,lowpass=f=3200","-f","s16le","-"],capture_output=True,check=True).stdout
    return np.frombuffer(b,np.int16).astype(np.float32)/32768
def find(S,x):
    n=len(S)+len(x);N=1<<int(np.ceil(np.log2(n)));x=x-x.mean();c=np.fft.irfft(np.fft.rfft(S,N)*np.conj(np.fft.rfft(x,N)),N)[:max(1,len(S)-len(x))]
    q=np.cumsum(np.r_[0,S.astype(np.float64)**2]);e=np.sqrt(np.maximum(q[len(x):len(x)+len(c)]-q[:len(c)],1e-3)*float((x**2).sum())+1e-9);r=c/e;k=int(r.argmax());return k/SR,float(r[k])
def iso(x,y,w):
    B=[]
    for a,b in zip(y,w):
        B.append([a,b,1])
        while len(B)>1 and B[-2][0]>B[-1][0]:p=B.pop();o=B[-1];o[0]=(o[0]*o[1]+p[0]*p[1])/(o[1]+p[1]);o[1]+=p[1];o[2]+=p[2]
    return np.concatenate([[b[0]]*b[2] for b in B])
W,H=432,768
def prep(f):
    h,w=f.shape[:2];k=W/w;return cv2.resize(f,(W,int(round(h*k))),interpolation=cv2.INTER_AREA)
SI=cv2.SIFT_create(2500)
def warp(s,v):
    a,da=SI.detectAndCompute(cv2.cvtColor(s,6),None);b,db=SI.detectAndCompute(cv2.cvtColor(v,6),None)
    if da is None or db is None or len(a)<30 or len(b)<30:return None
    m=[x for x,y in cv2.BFMatcher().knnMatch(da,db,k=2) if x.distance<.72*y.distance]
    if len(m)<25:return None
    A,i=cv2.estimateAffinePartial2D(np.float32([a[x.queryIdx].pt for x in m]),np.float32([b[x.trainIdx].pt for x in m]),ransacReprojThreshold=3)
    if A is None or i.sum()<25 or not .5<np.hypot(A[0,0],A[1,0])<4:return None
    return A
def cmpf(s,v,A):
    w=cv2.warpAffine(s,A,(v.shape[1],v.shape[0]),flags=cv2.INTER_AREA);ok=cv2.erode(cv2.warpAffine(np.full(s.shape[:2],255,np.uint8),A,(v.shape[1],v.shape[0])),np.ones((9,9)))>250
    a,b=[cv2.cvtColor(cv2.GaussianBlur(q,(0,0),2.5),cv2.COLOR_BGR2LAB).astype(np.float32) for q in(w,v)];x=a[...,0][ok];y=b[...,0][ok];k=(x//8).astype(int);u=[i for i in range(32) if (k==i).sum()>60]
    f=iso(u,[float(np.median(y[k==i])) for i in u],[float((k==i).sum()) for i in u]);r=np.zeros(v.shape[:2],np.float32);r[ok]=abs(y-np.interp(x,[i*8+4 for i in u],f))
    for c in(1,2):
        X=np.c_[a[...,c][ok]-128,x/128,np.ones(len(x))];t=b[...,c][ok]-128;g=np.ones(len(t),bool)
        for _ in range(3):q=np.linalg.lstsq(X[g],t[g],rcond=None)[0];d=abs(X@q-t);g=d<max(3,2.5*np.median(d))
        r[ok]=np.maximum(r[ok],d*1.6)
    return r,ok
def near(f,t,k=5):
    # кадры исходника t-k/30 … t+k/30 через ffmpeg: прямой переход по номеру кадра на айфонных .mov врёт
    a=max(0,t-k/30);n=2*k+1;i=json.loads(subprocess.run(["ffprobe","-v","error","-select_streams","v:0","-show_entries","stream=width,height:stream_side_data=rotation","-of","json",f],capture_output=True,text=True).stdout)["streams"][0]
    w,h=i["width"],i["height"]
    if any(abs(int(d.get("rotation",0)))%180==90 for d in i.get("side_data_list",[])):w,h=h,w
    h=int(round(h*W/w/2))*2;b=subprocess.run(["ffmpeg","-v","error","-ss",f"{a:.4f}","-i",f,"-vf",f"fps=30,scale={W}:{h}:flags=area","-frames:v",str(n),"-f","rawvideo","-pix_fmt","bgr24","-"],capture_output=True).stdout
    m=len(b)//(W*h*3);return [(j-round((t-a)*30),np.frombuffer(b,np.uint8,W*h*3,j*W*h*3).reshape(h,W,3)) for j in range(m)]
def check(src,out,n=16):
    S,V=au(src),au(out);cv=cv2.VideoCapture(out);fv=cv.get(5);D=len(V)/SR;R=[]
    def g(c,i):
        c.set(1,max(0,int(i)));o,f=c.read();return f if o else None
    for t in np.linspace(.9,D-1,n*2):
        x=V[int((t-.8)*SR):int((t+.8)*SR)]
        if np.sqrt((x**2).mean())<.004:continue
        p,r=find(S,x)
        if r<.45:continue
        k=int(p*SR);h=len(x)//2;cc=lambda a,b:float((a*b).sum()/np.sqrt((a**2).sum()*(b**2).sum()+1e-9))
        if min(cc(S[k:k+h],x[:h]),cc(S[k+h:k+2*h],x[h:2*h]))<.4:continue  # рядом склейка: звук из двух мест исходника
        i=int(round(t*fv));v=g(cv,i)
        if v is None:continue
        v=prep(v);ts=p+.8+(i/fv-t);N=near(src,ts);m=[q for o,q in N if o==0]
        if not m:continue
        if warp(m[0],v) is None:  # фронталка снимает зеркально, в ролике кадр развёрнут
            if warp(m[0][:,::-1].copy(),v) is None:continue
            N=[(o,q[:,::-1].copy()) for o,q in N]
        best=[]
        for o,q0 in N:
            a=warp(q0,v)
            if a is not None:q,ok=cmpf(q0,v,a);best.append((float(q[ok].mean()),o,q,ok))
        if not best:continue
        e,o,q,ok=min(best,key=lambda z:z[0]);R.append({"kadr":i,"ishodnik_s":round(ts,2),"chuzhoe":round(float((q[ok]>20).mean()),3),"guby":o});
    return R
if __name__=="__main__":
    R=check(*sys.argv[1:3]);B=[]
    if len(R)<3:B.append(f"кадров с Ахмедом сверено {len(R)}, нужно от 3: тот ли исходник? голос не менялся?")
    else:
        h=[x["chuzhoe"] for x in R];bad=[x for x in R if x["chuzhoe"]>.20]
        if np.median(h)>.14 or len(bad)>len(R)*.3:B.append("фон не как снят: кадры "+", ".join(str(x["kadr"]) for x in bad[:8])+f" (медиана чужого {np.median(h):.0%})")
        g=float(np.median([x["guby"] for x in R]))
        m=[x for x in R if abs(x["guby"])>=3]
        if abs(g)>=2 or len(m)>=2:B.append("губы мимо голоса: "+", ".join(f'кадр {x["kadr"]} на {x["guby"]:+d}' for x in (m or R)[:6]))
    json.dump({"bad":B,"kadry":R},open(sys.argv[3] if len(sys.argv)>3 else "/dev/null","w"),ensure_ascii=False,indent=1)
    print("НЕТ: "+"; ".join(B) if B else f"чисто: {len(R)} кадров, чужого {np.median([x['chuzhoe'] for x in R]):.1%}, губы {np.median([x['guby'] for x in R]):+.0f} кадр");sys.exit(bool(B))
