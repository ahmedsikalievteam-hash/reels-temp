# e3 «Не говори / говори» (реф. @theleylagreenhill). Координаты — масштаб 720, вывод 1080x1920.
import json,subprocess,sys,numpy as np,cv2,freetype as FT
S=1.5;W,H=1080,1920;SS=3
K=json.load(open('cuts.json'));WD=json.load(open('out_raw.json'))
FR=[f for a,b in K for f in range(a,b)];NF=len(FR);J=[int(x) for x in np.cumsum([b-a for a,b in K])[:-1]]
TB_,MO="gf/Rubik.ttf","gf/Montserrat.ttf"
# ---------- текст
def face(f,wg,size):
    F=FT.Face(f);ax=dict(wght=wg,wdth=100);F.set_var_design_coords([ax.get(a.tag,a.default) for a in F.get_variation_info().axes]);F.set_char_size(int(size*S*SS*64));return F
def runs(rs):   # [(текст,шрифт,вес,кегль,трек em)] -> маска SS, ширина; база на 0
    G=[];x=0
    for t,f,wg,size,tr in rs:
        F=face(f,wg,size)
        for ch in t:
            F.load_char(ch,FT.FT_LOAD_NO_HINTING|FT.FT_LOAD_NO_BITMAP|FT.FT_LOAD_RENDER);b=F.glyph.bitmap
            if b.rows:G.append((np.array(b.buffer,np.uint8).reshape(b.rows,b.pitch)[:,:b.width].copy(),x+F.glyph.bitmap_left,F.glyph.bitmap_top))
            x+=F.glyph.advance.x/64+tr*size*S*SS
    x0=min(g[1] for g in G);x1=max(g[1]+g[0].shape[1] for g in G);up=max(g[2] for g in G);dn=max(g[0].shape[0]-g[2] for g in G)
    P=int(26*S*SS)//SS*SS;w=int(np.ceil((x1-x0+2*P)/SS))*SS;h=int(np.ceil((up+dn+2*P)/SS))*SS;m=np.zeros((h,w),np.uint8)
    for a,gx,gt in G:
        X=int(round(gx-x0))+P;Y=P+up-gt;m[Y:Y+a.shape[0],X:X+a.shape[1]]=np.maximum(m[Y:Y+a.shape[0],X:X+a.shape[1]],a)
    return m,(x1-x0)/S/SS,P,up
def dn(m):return cv2.resize(m,(m.shape[1]//SS,m.shape[0]//SS),interpolation=cv2.INTER_AREA).astype(np.float32)/255
def over(dst,col,a):   # предумноженное rgba поверх
    dst[...,:3]=dst[...,:3]*(1-a[...,None])+np.array(col,np.float32)*a[...,None];dst[...,3]=dst[...,3]*(1-a)+a
def sprite(rs,col,x,base,align='c',stroke=0,scol=(255,255,255),sh=((0,1.5,2.2,.85),)):
    m,w,P,up=runs(rs);a=dn(m);sp=np.zeros(a.shape+(4,),np.float32);sa=a
    if stroke:
        r=int(round(stroke*S*SS));sa=dn(cv2.dilate(m,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*r+1,2*r+1))))
    for dx,dy,bl,op in sh:
        q=cv2.GaussianBlur(sa,(0,0),bl*S);q=cv2.warpAffine(q,np.float32([[1,0,dx*S],[0,1,dy*S]]),(q.shape[1],q.shape[0]));over(sp,(0,0,0),np.clip(q*op*1.25,0,op))
    if stroke:over(sp,scol,sa)
    over(sp,col,a)
    X=x*S-(w*S/2 if align=='c' else 0)-P/SS;return sp,int(round(X)),int(round(base*S-(P+up)/SS)),w
def put(im,sp,x,y,al=1.):
    h,w=sp.shape[:2];x0,y0=max(0,x),max(0,y);x1,y1=min(W,x+w),min(H,y+h)
    if x1<=x0 or y1<=y0 or al<=0:return
    s=sp[y0-y:y1-y,x0-x:x1-x];r=im[y0:y1,x0:x1].astype(np.float32);im[y0:y1,x0:x1]=np.clip(r*(1-s[...,3:]*al)+s[...,:3]*al+.5,0,255).astype(np.uint8)
# ---------- время
ws=[w['w'] for w in WD]
def at(seq,k=0):
    q=seq.split();i=[i for i in range(len(ws)) if ws[i:i+len(q)]==q];assert len(i)>k,(seq,i);return WD[i[k]]['s']
def snap(t,r=.17):   # к ближайшей склейке
    j=min(J,key=lambda j:abs(j/30-t));return j/30 if abs(j/30-t)<=r else round(t*30)/30

# ---------- цвет: баланс белого камеры прыгает — выравниваем по стене, окно не переходит через скачок
WL=np.load('wall.npy').astype(np.float32);_d=np.abs(np.diff(WL/WL.sum(1,keepdims=True),axis=0)).max(1);_j=[0]+[int(i)+1 for i in np.where(_d>.006)[0]]+[len(WL)]
G=np.zeros_like(WL)
for a_,b_ in zip(_j[:-1],_j[1:]):
    for i in range(a_,b_):G[i]=np.median(WL[max(a_,i-9):min(b_,i+10)],0)
for a_,b_ in zip(_j[:-1],_j[1:]):   # короткий дрейф баланса (12 кадров) — покадрово, без рывков
    if b_-a_<9:
        for i in range(a_,b_):G[i]=WL[max(0,i-1):i+2].mean(0) if a_<i<b_-1 else WL[i]
REF=np.float32([118,143,162])
GAIN=REF/G;GAIN[2057:]=GAIN[2050:2057].mean(0)   # в хвосте капюшон закрывает участок стены
# ---------- таблица
RED,GRN=(16,10,134),(62,92,16);TR,TG=(82,90,255),(120,214,74);WHT=(255,255,255)
ROWS=[("100 000","сто тысяч","100 штук","сто штук"),("договор","договор","соглашение","соглашение"),("варианты","варианты","возможности","возможности"),("стоимость","стоимость","вложения","вложения"),("дорого","дорого","премиально","премиально"),("базовый","базовый","необходимый","необходимый")]
XL,XR,BW,BH,Y0,PIT=210,510,262,49.5,762,57;SH=((0,1.5,1.4,.75),(1,3,4,.7))
FS_=38.6
def tx(t,x,b,col=WHT):return sprite([(t,TB_,650,FS_,-.035)],col,x,b,sh=SH)
def head(w1,c1,x):   # цветное слово + «говори»
    m1=runs([(w1+" ",TB_,650,FS_,-.035)]);full=runs([(w1+" говори",TB_,650,FS_,-.035)])[1];w=runs([(w1,TB_,650,FS_,-.035)])[1];g=runs([("говори",TB_,650,FS_,-.035)])[1]
    return [sprite([(w1,TB_,650,FS_,-.035)],c1,x-full/2,Y0-27,'l',sh=SH),sprite([("говори",TB_,650,FS_,-.035)],WHT,x+full/2-g,Y0-27,'l',sh=SH)]
HEAD=head("не",TR,XL)+head("лучше",TG,XR)
CELLS=[]
for i,(l,sl,r,sr) in enumerate(ROWS):
    b=Y0+i*PIT+35.5
    CELLS.append((tx(l,XL,b),at(sl)-.2,XL,-1,RED,i));CELLS.append((tx(r,XR,b),at(sr)-.2,XR,1,GRN,i))
TEND=round(at("почему одно")*30-1)/30;SL=.5
print("ширины",[round(c[0][3]) for c in CELLS],"макс",BW)
def bar(im,x,y,col,blur):
    x0,x1=int((x-BW/2)*S),int((x+BW/2)*S);y0,y1=int(y*S),int((y+BH)*S);p=int(8*S)
    h,w=y1-y0+2*p,x1-x0+2*p;sp=np.zeros((h,w,4),np.float32);sp[...,:3]=col;a=np.zeros((h,w),np.float32);a[p:-p,p:-p]=1;a=cv2.GaussianBlur(a,(0,0),.9)
    if blur>1:a=cv2.blur(a,(int(blur)|1,1))
    g=1.10-.2*np.linspace(0,1,h,dtype=np.float32)[:,None];sp[...,:3]=sp[...,:3]*g[...,None]*a[...,None];sp[...,3]=a;put(im,sp,x0-p,y0-p)
def table(im,t):
    if t>=TEND:return
    for s in HEAD:put(im,s[0],s[1],s[2])
    for s,t0,x,d,col,i in CELLS:
        p=(t-t0)/SL;y=Y0+i*PIT
        if p>0:put(im,s[0],s[1],s[2],min(1,p*4))
        if p<1:
            q=max(0,p);off=d*(q**2.6)*(BW+170);v=2.6*q**1.6*(BW+170)/SL/30*S*.22 if q else 0;bar(im,x+off,y,col,v)
# ---------- слова после таблицы: по одному, короткие предлоги — со следующим словом
k0=[i for i in range(len(ws)) if ws[i:i+2]==["почему","одно"]][0];SUB=[];i=k0
CAP={"карта":"«КАРТА»","все":"всё","твое":"твоё","много":"многое"}
while i<len(WD):
    t=WD[i]['s'];w=CAP.get(ws[i],ws[i])
    while i+1<len(WD) and (WD[i+1]['s']-t<.14 or ws[i] in("в","с","к","не","у")):i+=1;w+=" "+CAP.get(ws[i],ws[i])
    SUB.append([t,WD[i]['e'],w]);i+=1
FS=[int(round(c[0]*30)) for c in SUB]+[NF]
for k in range(1,len(FS)-1):FS[k]=max(FS[k],FS[k-1]+4)
OUT=[min(FS[k+1],int(round(SUB[k][1]*30))+9) for k in range(len(SUB))]
OUT[-1]=NF
json.dump([{"t":round(f/30,3),"text":c[2]} for f,c in zip(FS,SUB)],open('subs.json','w'),ensure_ascii=False,indent=1);print(len(SUB),"слов:"," | ".join(c[2] for c in SUB))
SP=[sprite([(c[2],MO,800,52,-.05)],WHT,360,860,stroke=1.5,scol=(0,0,0),sh=((0,1.5,3,.5),)) for c in SUB];print("слово макс",max((round(s[3]),c[2]) for s,c in zip(SP,SUB)))
# ---------- крупность, как у автора: три плана, смена по фразам и на склейках
ZT=[(0,1.12),(at("звучит меньше"),1.24),(J[0]/30,1.0),(at("никогда не говори варианты"),1.12),(at("говори возможности"),1.24),(at("никогда не говори стоимость"),1.0),(at("говори вложения"),1.12),(J[1]/30,1.24),(at("говори премиально"),1.0),(at("никогда не говори базовый"),1.12),(at("говори необходимый"),1.24),(at("почему одно"),1.0),(at("потому что от"),1.12),(at("а без эмоций"),1.24),(at("и самые"),1.0),(at("а если тебе"),1.12),(at("может дело"),1.24),(at("проверь что"),1.0),(at("напиши слово"),1.12),(at("которая поможет"),1.24)]
ZF=[(0 if t==0 else (int(round(t*30)) if any(abs(t*30-j)<.01 for j in J) else int(round(t*30))-1),z) for t,z in ZT]
AX,AY=360,95
def maps(z):
    y,x=np.mgrid[0:H,0:W].astype(np.float32);x=(x+.5)/S;y=(y+.5)/S;return cv2.convertMaps((AX+(x-AX)/z-.5).astype(np.float32),(AY+(y-AY)/z-.5).astype(np.float32),cv2.CV_32FC1)
MP={z:maps(z) for z in{z for _,z in ZT}}
# ---------- тёмный фон, как у автора: стена уходит в полумрак, лицо и руки светлые
AL=np.concatenate([np.load(f'mat_{a}.npy') for a in(0,517,1034,1551)])   # маска человека (RobustVideoMatting)
EDGEFIX=[(910,932),(1100,1112),(1128,1225)]   # здесь RVM теряет палец у края
BGK=.36
_yy,_xx=np.mgrid[0:1280,0:720].astype(np.float32);_q=np.clip((_yy-1040)/60,0,1)*np.maximum(np.clip((_xx-655)/30,0,1),np.clip((45-_xx)/25,0,1));CORN=np.minimum(1-_q,1-np.clip((_xx-545)/25,0,1)*np.clip((_yy-890)/30,0,1))   # светлые кусочки в нижних углах
DITH=np.random.default_rng(1).uniform(0,1,(H,W,1)).astype(np.float32);LIFT=1.10
def fill(k):
    c,_=cv2.findContours(k,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE);o=np.zeros_like(k);cv2.drawContours(o,c,-1,255,cv2.FILLED);return o
def hands(img,g):   # руки у краёв: hand — расширенная без дыр (угол её не гасит), edge — точная, чуть сжатая (в альфу, без каймы)
    e=img[480:].astype(np.float32)*g;sk=((e[...,2]>1.3*e[...,1])&(e[...,2]>38)).astype(np.uint8)*255;sk[:,70:535]=0
    sk=cv2.morphologyEx(sk,cv2.MORPH_OPEN,np.ones((5,5),np.uint8));nn,lb,ss,_=cv2.connectedComponentsWithStats(sk)
    for q in range(1,nn):
        if ss[q,4]<1500:
            u=e[lb==q]
            if np.median(u[:,2]/(u[:,1]+1))<1.5:sk[lb==q]=0
    P=30;b=cv2.copyMakeBorder(sk,P,P,P,P,cv2.BORDER_REPLICATE);big=fill(cv2.morphologyEx(b,cv2.MORPH_CLOSE,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(27,27))))[P:-P,P:-P]
    big=cv2.GaussianBlur(cv2.dilate(big,np.ones((9,9),np.uint8)),(0,0),2.5).astype(np.float32)/255
    hole=cv2.bitwise_and(fill(sk),cv2.bitwise_not(sk));nh,lh,sh_,_=cv2.connectedComponentsWithStats(hole);sf=sk.copy()   # заливаем только мелкие дырки (блики), стену между пальцами — нет
    for q in range(1,nh):
        if sh_[q,4]<250:sf[lh==q]=255
    sm=cv2.GaussianBlur(cv2.erode(sf,np.ones((5,5),np.uint8)),(0,0),1.).astype(np.float32)/255;sm[:,:640]=0
    H_=np.zeros((1280,720),np.float32);E_=H_.copy();H_[480:]=big;E_[480:]=sm;return H_,E_
def frame(img,n):
    t=n/30;z=[q for f,q in ZF if f<=n][-1];m=MP[z];im=cv2.remap(img,m[0],m[1],cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE).astype(np.float32)
    hand,edge=hands(img,GAIN[FR[n]])
    cr=np.maximum(CORN,hand);a=cv2.resize(AL[FR[n]],(720,1280),interpolation=cv2.INTER_CUBIC).astype(np.float32);a=cv2.GaussianBlur(np.clip((a-140)*255/105,0,255),(0,0),1.0)
    if n==1118:   # один кадр: кончик пальца отдельно от руки, маска его рвёт
        u=cv2.GaussianBlur(img[480:640,600:].astype(np.float32)*GAIN[FR[n]],(0,0),2);q=np.clip((u[...,2]/(u[...,1]+1)-1.2)/.35,0,1);a[480:640,600:]=cv2.GaussianBlur(q,(0,0),2)*255
    a=np.maximum(a*cr,edge*255) if any(p<=n<=q for p,q in EDGEFIX) else a*cr
    if n in(1698,1699):   # быстрый взмах: RVM берёт смазанную стену за руку — ограничиваем краснотой кожи
        u=cv2.GaussianBlur(img[440:626,540:].astype(np.float32)*GAIN[FR[n]],(0,0),.8);q=np.clip((u[...,2]/(u[...,1]+1)-1.34)/.14,0,1);q[u.max(2)<70]=1;a[440:626,540:]=np.minimum(a[440:626,540:],cv2.GaussianBlur(q,(0,0),.8)*255)
    a=cv2.remap(a,m[0],m[1],cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)/255
    im=np.clip(im*(GAIN[FR[n]]*LIFT)*(BGK+(1-BGK)*a)[...,None]*cv2.remap(.08+.92*cr,m[0],m[1],cv2.INTER_LINEAR)[...,None]+DITH,0,255).astype(np.uint8)
    table(im,t)
    k=max([i for i in range(len(SUB)) if FS[i]<=n],default=None)
    if k is not None and n<OUT[k]:put(im,*SP[k][:3])
    return im
if __name__=="__main__":
    c=cv2.VideoCapture('src.mp4')
    if sys.argv[1]=="--still":
        for t in map(float,sys.argv[2].split(",")):
            n=int(round(t*30));c.set(cv2.CAP_PROP_POS_FRAMES,FR[n]);cv2.imwrite(f"still_{t}.png",frame(c.read()[1],n))
        sys.exit()
    a,b=int(sys.argv[2]),min(NF,int(sys.argv[3]));c.set(cv2.CAP_PROP_POS_FRAMES,FR[a]);pos=FR[a]-1;last=None
    e=subprocess.Popen(f"ffmpeg -v error -y -f rawvideo -pix_fmt bgr24 -s {W}x{H} -r 30 -i - -vf scale=out_color_matrix=bt709:out_range=tv -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:v libx264 -threads 1 -bsf:v h264_metadata=colour_primaries=1:transfer_characteristics=1:matrix_coefficients=1 -crf 18 -preset veryfast -pix_fmt yuv420p".split()+[sys.argv[1]],stdin=subprocess.PIPE)
    for n in range(a,b):
        while pos<FR[n]:
            ok,im=c.read();pos+=1
            if ok:last=im
        e.stdin.write(frame(last,n).tobytes())
    e.stdin.close();e.wait();print("ok",a,b)
