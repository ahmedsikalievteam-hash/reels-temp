from body import *
V1=json.load(open('v1.json'));C1=json.load(open('v1_cuts.json'));K1=json.load(open('k.json'))['k1'];H1N=C1[K1][0];H2N=C2[K][0]
FIX.update({'на':'на','маркетинге':'маркетинге','лет':'лет','двух':'2','миллионов':'миллионов','долларов':'долларов','кто':'кто-то','то':'','лично':'лично'})
PUN.update({'хвастаюсь':',','маркетинге':',','соцсетях':'','хорош':'.','занимаюсь':'.','клиентов':'.','люди':'.','программы':',','консультации':',','лично':'.','сделал':''})
# ---------- ХУК 2: «я не хвастаюсь»
A2=words(V2,C2,0,H2N)
def a2(w,n=0):return [f for x,f in A2 if x==w][n]
def sg(A,a,b):return [w for w in A if a<=w[1]<b]
E2=[c[0] for c in C2[:K]]+[H2N]
def f2(cam,i):
    no=a2('но');vo=next(f for x,f in A2 if x=='я' and f>a2('хорош'));vo=min(E2,key=lambda e:abs(e-vo));bo=a2('больше');bo=min(E2,key=lambda e:abs(e-bo))
    if i<no:
        d,mb=snap(i,0,.16,10);F=cam.frame(i,1.06+d+.03*i/no,mb*1.2);k=1-ease(i/9)
        if k>0:g=(F@np.float32([.114,.587,.299]))[...,None];F=F*(1-k)+(g*.62)*k
        cap(F,[['Я не',1,a2('хвастаюсь')],['хвастаюсь,',a2('хвастаюсь'),no]],i,CY,66,big={'хвастаюсь':150});return F
    if i<vo:
        q=i-no;F=white();g=sp('grid',lambda:spr(grid()));e=back(min(1,q/10),1.1);put(F,g,540,985,.84+.10*e+.0004*q,min(1,(q+1)/5))
        m=a2('маркетинге');s_=a2('соцсетях');x=next(f for w,f in A2 if w=='я' and f>s_);oc=a2('очень');ho=a2('хорош')
        if i<m:put(F,text('но в',66,BKT),540,300,*pop(q))
        else:
            q1=i-m;put(F,text('в маркетинге,',126,BKT,p=SER),540,262,1+.08*(1-ease(q1/8)),min(1,(q1+1)/4),8*(1-ease(q1/6)))
            if i>=s_-4:q2=i-s_+4;put(F,text('в соцсетях',126,BKT,p=SER),540,396,1+.08*(1-ease(q2/8)),min(1,(q2+1)/4),8*(1-ease(q2/6)))
        L=[('я',x),('очень',oc),('хорош',ho)]
        if i>=x:
            wd=[text(t,104,BKT) for t,_ in L];ws=[w[1].shape[1]-48 for w in wd];tot=sum(ws)+2*30;X=540-tot/2
            for (t,f0),w,c in zip(L,ws,wd):
                if i>=f0:sc,o=pop(i-f0,6);put(F,c,X+w/2,1590,sc,o)
                X+=w+30
        return F
    if i<bo:
        F=face(cam,i,vo,bo,1.10);let=a2('лет');vs=a2('восемь')
        if vs<=i<a2('уже'):put(F,text('8 лет' if i>=let else '8',170,shadow=14),540,CY+20,*pop(i-(let if i>=let else vs),6))
        else:cap(F,sp('h2b',lambda:groups(sg(A2,vo,bo),bo)),i,CY,62)
        return F
    q=i-bo;F=white();dl=a2('долларов')+6-bo;pr=a2('продаж')-bo;n=int(2000000*ease(q/dl)**1.15) if q<dl else 2000000;t=f"{n:,}".replace(',',' ')+(' $' );bump=1+.07*math.sin(math.pi*min(1,max(0,(q-dl)/7)))
    put(F,text(t,168,BKT,tr=-.045),540,800,bump*(1 if q else .9),min(1,(q+1)/3))
    if q>=pr:qq=q-pr;put(F,text('продаж',170,BKT,p=SER),540,985,1+.08*(1-ease(qq/8)),min(1,(qq+1)/4),8*(1-ease(qq/6)))
    G=sp('h2c',lambda:[x for x in groups(sg(A2,bo,H2N),H2N) if 'продаж' not in x[0]]);cap(F,G,i,1180,76,BKT,0);return F
# ---------- ХУК 1: айпад
A1=words(V1,C1,0,H1N)
def a1(w,n=0):return [f for x,f in A1 if x==w][n]
E1=[c[0] for c in C1[:K1]]+[H1N]
Hm=cv2.getPerspectiveTransform(np.float32([[0,0],[1194,0],[1194,834],[0,834]]),np.float32([[58,975],[812,1018],[920,1568],[92,1764]]))
def poly(P):return cv2.perspectiveTransform(np.float32(P)[None],Hm)[0]
def pad_prep():
    m=np.zeros((HH,W),np.uint8);cv2.fillPoly(m,[np.int32(poly([(114,71),(452,71),(452,850),(114,850)]))],255);SP['lm']=(cv2.GaussianBlur(m,(0,0),2.2)/255.).astype(np.float32)
    m=np.zeros((HH,W),np.uint8);cv2.fillPoly(m,[np.int32(poly([(740,350),(985,350),(985,600),(740,600)]))],255);SP['bm']=m;SP['bs']=(cv2.GaussianBlur(m,(0,0),9)/255.).astype(np.float32)
def padtext(F,t,z,x,y,col,op,dy=0,blur=0):
    """текст лежит на экране айпада, в его перспективе"""
    rgb,al=text(t,z*2,col,p=SER);h,w=al.shape;a=al*op
    if blur>.3:a=cv2.GaussianBlur(a,(0,0),blur)
    T=np.float32([[.5,0,x-w/4],[0,.5,y+dy-h/4],[0,0,1]]);A=cv2.warpPerspective(a,Hm@T,(W,HH),flags=cv2.INTER_AREA)[...,None];return F*(1-A)+np.float32(col[::-1])*A
CB=None
def f1(cap_,i):
    global CB
    r,f=cap_.read();f=cv2.resize(f,(W,HH),interpolation=cv2.INTER_AREA)
    if 'lm' not in SP:pad_prep()
    # имена и аватарки размываем, рука остаётся чёткой
    yc=cv2.cvtColor(f,cv2.COLOR_BGR2YCrCb);sk=((yc[...,1]>141)&(yc[...,0]<215)).astype(np.uint8);sk[:930]=0;sk[:,640:]=0;sk=cv2.morphologyEx(sk,cv2.MORPH_OPEN,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(57,57)));n,lb,st,_=cv2.connectedComponentsWithStats(sk);hm=np.zeros_like(sk)
    for k in range(1,n):
        if st[k,4]>9000:hm[lb==k]=1
    hm=cv2.GaussianBlur(hm.astype(np.float32),(0,0),3.5)
    fb=f.astype(int);bu=((fb[...,0]>150)&(fb[...,0]-fb[...,2]>70)&(fb[...,0]-fb[...,1]>45)).astype(np.uint8);bu[:,:325]=0;bu=cv2.morphologyEx(bu,cv2.MORPH_OPEN,np.ones((9,9)));bu=cv2.morphologyEx(bu,cv2.MORPH_CLOSE,np.ones((9,15)));nb,lb2,sb,_=cv2.connectedComponentsWithStats(bu);bu=np.isin(lb2,[k for k in range(1,nb) if sb[k,3]>=21 and sb[k,2]>=70 and sb[k,4]>.62*sb[k,2]*21]).astype(np.uint8);bk=cv2.dilate(bu,np.ones((9,9)));bu=cv2.GaussianBlur(cv2.dilate(bu,np.ones((3,3))).astype(np.float32),(0,0),1.5);hm=np.maximum(hm,bu)
    F=f.astype(np.float32);wb=(1-bk.astype(np.float32))[930:1800,:560,None]+.004;gb=lambda z_:cv2.GaussianBlur(cv2.GaussianBlur(z_,(25,1),0),(0,0),11).reshape(z_.shape);bl=gb(F[930:1800,:560]*wb)/gb(wb);m=(SP['lm']*(1-np.clip(hm,0,1)))[930:1800,:560,None];F[930:1800,:560]=F[930:1800,:560]*(1-m)+bl*m
    # пустая правая половина: убрать «Ваши действия»
    x0,y0,x1,y1=520,1090,900,1480;c=F[y0:y1,x0:x1];sm=cv2.resize(c,None,fx=.25,fy=.25,interpolation=cv2.INTER_AREA);mm=(cv2.resize(SP['bm'][y0:y1,x0:x1],(sm.shape[1],sm.shape[0]))>0).astype(np.uint8);ip=cv2.inpaint(sm.astype(np.uint8),mm,5,cv2.INPAINT_TELEA);ip=cv2.resize(cv2.GaussianBlur(ip.astype(np.float32),(0,0),4),(x1-x0,y1-y0),interpolation=cv2.INTER_CUBIC);b=SP['bs'][y0:y1,x0:x1,None];F[y0:y1,x0:x1]=c*(1-b)+ip*b
    t=np.linspace(0,1,256);cc=np.clip(t**.93+.05*np.sin(2*np.pi*(t-.5)),0,1);F=cv2.LUT(np.clip(F,0,255).astype(np.uint8),(cc*255).astype(np.uint8)).astype(np.float32)
    ch=E1[1];hp=a1('поработать');lx=a1('лично');pr=a1('программы');ko=a1('консультации');sc=min(E1,key=lambda e:abs(e-a1('сейчас',1)))
    # строки на экране: кто куда хочет
    for j,(t_,f0) in enumerate((('на программы',pr-3),('на консультации',ko-3),('лично со мной',lx-3))):
        if i>=f0 and i<sc+40:
            q=i-f0;nx=[pr-3,ko-3,lx-3,9999][j+1];k=1 if i<nx else .30;F=padtext(F,t_,66,850,352+j*104,(16,16,18),k*min(1,(q+1)/5)*(1 if i<sc else max(0,1-(i-sc)/8)),(1-ease(q/8))*22,9*(1-ease(q/7)))
    # уведомления вылетают из айпада
    SB=sp('subs',subs);T0=[2,15,28,41,54,66]
    if i<ch+10:
        out=ease((i-ch+2)/9) if i>=ch-2 else 0
        live=[(j,f0) for j,f0 in enumerate(T0) if i>=f0]
        for j,f0 in live:
            age=sum(ease((i-g)/9) for g in T0[j+1:] if i>=g)
            if age>3.2:continue
            q=i-f0;e=back(min(1,q/9),1.5);y=1462-age*171;s_=(.45+.55*e)*(1-.055*age);o=min(1,(q+1)/4)*(1-max(0,min(1,(age-1.6)/1.1)))*(1-out)
            put(F,SB[j],690+(1-min(1,e))*20,y+(1-min(1,e))*70+out*130,s_*.94,o)
    # камера: он ближе к центру, лёгкий наезд, в конце влетаем в белый экран
    z=1.09+.04*i/H1N;d,mb=snap(i,0,.10,9);z+=d
    for e in E1[1:-1]:
        if i>=e:z+=.012
    cx,cy=1080,690;n0=H1N-11;B0=np.float32([[z,0,cx*(1-z)],[0,z,cy*(1-z)],[0,0,1]]);tx,ty=(B0@np.float32([742,1330,1]))[:2];z2=1
    if i>=n0:
        u=(i-n0+1)/11;z2=math.exp(2.9*u**2.0);mb=.10*u
    def mat(q):
        Z=np.float32([[q,0,tx*(1-q)],[0,q,ty*(1-q)],[0,0,1]])
        if i<n0:Z=np.float32([[q,0,540*(1-q)],[0,q,760*(1-q)],[0,0,1]])
        return (Z@B0)[:2]
    g=np.clip(F,0,255).astype(np.uint8);F=cv2.warpAffine(g,mat(z2),(W,HH),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE).astype(np.float32)
    if mb>.004:
        for j in range(1,7):F+=cv2.warpAffine(g,mat(z2*(1+mb*j/7)),(W,HH),borderMode=cv2.BORDER_REPLICATE).astype(np.float32)
        F/=7
    G=sp('h1',lambda:groups(A1,H1N))
    if i<n0+8:cap(F,G,i,925,64,shadow=10,big={'каждую':88,'минуту':112,'новые':88,'люди':112})
    if i>=n0+4:k=((i-n0-3)/7)**1.5;F=F*(1-k)+254*k
    return F
def rh1(out):
    v=cv2.VideoCapture('bH1.mp4');w=writer(out)
    for i in range(H1N):w.stdin.write(np.clip(f1(v,i)+.5,0,255).astype(np.uint8).tobytes())
    w.stdin.close();w.wait()
def rh2(out):
    c=Cam('bH2.mp4',np.load('th.npy'),E2);w=writer(out)
    for i in range(H2N):w.stdin.write(np.clip(f2(c,i)+.5,0,255).astype(np.uint8).tobytes())
    w.stdin.close();w.wait()
if __name__=='__main__':
    print(H1N,H2N,E1,E2,'\n',A1,'\n',A2)
    c=Cam('bH2.mp4',np.load('th.npy'),E2);I=[0,2,5,12,18,27,34,45,56,64,72,82,96,106,112,122,136,142,155,170,185,200,220,238]
    from sheet import sheet
    sheet(lambda i:f2(c,i),I,'sh_h2.jpg',8,300)
    v=cv2.VideoCapture('bH1.mp4');D={};J=[0,4,9,16,28,40,55,70,77,80,86,100,118,135,150,175,200,215,232,250,270,290,300,303,306,308]
    for i in range(H1N):
        if i in J:D[i]=f1(v,i).copy()
        else:v.grab()
    sheet(lambda i:D[i],J,'sh_h1.jpg',9,290)
