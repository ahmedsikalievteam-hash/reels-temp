from assets import *
V2=json.load(open('v2.json'));C2=json.load(open('v2_cuts.json'));K=json.load(open('k.json'))['k2'];OFF=C2[K][0]
EDB=[c[0]-OFF for c in C2[K:]]+[1602]
def words(js,cuts,off,end):
    """слова → кадры; старт слова после стыка не раньше куска"""
    st=[c[0] for c in cuts];o=[]
    for w in js:
        f=w['s']*30+1.2
        for s in st:
            if abs(f-s)<5 and f<s+2:f=s+1
        if off<=round(f)<end:o.append([w['w'],int(round(f))-off])
    return o
W2=words(V2,C2,OFF,OFF+1602)
def at(w,n=0):
    return [f for x,f in W2 if x==w][n]
N=1602
# границы сцен
S={}
S['nach']=at('начинать');S['ya1']=[f for x,f in W2 if x=='я' and f>at('нуля')][0];S['perv']=at('первое');S['nik']=at('ник');S['vop']=[f for x,f in W2 if x=='в' and f>at('занимаешься')][0];S['p1']=at('первая');S['p2']=at('вторая');S['p3']=at('третья');S['vt']=at('второе');S['razb']=[f for x,f in W2 if x=='и' and f>at('тему')][0];S['kazh']=at('каждый');S['inst']=[f for x,f in W2 if x=='в' and f>S['kazh']][0];S['povt']=[f for x,f in W2 if x=='и' and f>at('просмотров')][0];S['potom']=at('потом');S['huki']=at('хуки');S['form']=at('форматы');S['temy']=at('темы');S['pros']=[f for x,f in W2 if x=='и' and f>at('темы')][0];S['vse']=[f for x,f in W2 if x=='и' and f>at('просмотры')][0];S['tret']=at('третье');S['nap30']=at('написал');S['dob']=[f for x,f in W2 if x=='и' and f>at('темах')][0];S['chet']=at('четвертое')-4;S['napsl']=at('напиши');S['blog']=at('блог')
S['nab']=at('набирал')
# подтянуть границы сцен к стыкам речи
for k in S:
    n=min(EDB,key=lambda e:abs(e-S[k]))
    if abs(n-S[k])<=5:S[k]=n
if __name__=='__main__':print(S);print(EDB);print(W2)
# --- титры: группы слов
FIX={'четвертое':'четвёртое','твое':'твоё','ее':'её','токе':'ТикТоке','инстаграм':'Инстаграм','инстаграме':'Инстаграме','тик':'','каждый':'каждый','второе':'Второе','потом':'Потом','напиши':'Напиши','залетных':'залётных','все':'всё','нику':'ник','пятьдесят':'50','тридцать':'30','десять':'10','восемь':'8','блог':'«Блог»'}
PUN={'зовут':',','хуки':',','форматы':',','темы':',','директ':'.','нуля':',','что':'','самое':'','главное':':','бесплатную':'','диагностику':'.','застрял':'','день':'.','опыт':'.','маленьких':'.','роликов':'.','просмотров':'.','миссия':'.','результаты':'.','строчки':'.','занимаешься':'.','имя':'.','схеме':'.'}
JOIN={'в','на','с','и','не','я','бы','а','мне','его','её','ее','что','ты','их','за','из','как','она','тик','о','от','до'}
def groups(ws,end):
    """одно слово на экране; служебные слова приклеиваются к следующему"""
    G=[];buf=[];st=None
    for i,(w,f) in enumerate(ws):
        if st is None:st=f
        buf.append(w);nx=ws[i+1][1] if i+1<len(ws) else end
        if w in JOIN and i+1<len(ws) and nx-st<14 and len(buf)<3 and ws[i+1][0] not in('тридцать','десять'):continue
        t=' '.join(x for x in (FIX.get(b,b) for b in buf) if x);t+=PUN.get(w,'')
        if not t and G:G[-1][2]=nx
        else:G.append([t,st,nx])
        buf=[];st=None
    return G
def cap(F,G,i,y,z=62,fill=(255,255,255),shadow=9,big={}):
    for t,a,b in G:
        if a<=i<b:
            k=next((v for q,v in big.items() if q in t),None);zz=k or z;s,o=pop(i-a);put(F,text(t,zz,fill,shadow=shadow),540,y,s,o);return
CY=1172
BKT=(14,14,16)
def snap(i,a,amp=.20,n=9):  # въезд в кадр: резко крупно → на место
    x=(i-a)/n
    return (amp*(1-ease(x)),amp*(ease(min(1,x+1/n))-ease(x))) if x<1 else (0,0)
SP={}
def sp(k,f):
    if k not in SP:SP[k]=f()
    return SP[k]
def face(cam,i,a,b,z=1.06,push=.035):
    d,mb=snap(i,a);return cam.frame(i,z+push*(i-a)/max(1,b-a)+d,mb*1.3)
def seg(a,b):return [w for w in W2 if a<=w[1]<b]
def phones(i,a):
    q=i-a;tt=next(f for x,f in W2 if x=='тик')-a;so=at('сохранял')-a;nb=at('набрал')-a;bo=at('больше',0)-a
    F=white();F[960:]=3
    def ph(kind,t0):
        ty=(q-t0-3)/12;ty=min(1,max(0,ty));g=q-t0-18;sc=None if g<0 else 150*ease(g/26)+.9*max(0,g);o=min(1,max(0,(q-nb)/8));sv=min(1,max(0,(q-bo-(5 if kind=='ig' else 11))/12));return phone(kind,(ty,None if sc is None else min(330,sc),o,sv),392,800)
    k=round(q)
    e=back(min(1,q/9),1.1);put(F,spr(ph('ig',0)),540,470+(1-e)*520,.93,min(1,q/3))
    if q>=tt:
        e=back(min(1,(q-tt)/9),1.1);put(F,spr(ph('tt',tt)),540,1494+(1-e)*420,.93,min(1,(q-tt)/3))
    return F
def topics(i,a,b):
    q=i-a;F=white();T=['Хуки','Сторис','Продажи','Личный бренд','Прогрев','Монтаж','Оффер','Идеи','Воронка','Контент-план'];t10=at('десять')-a
    def pill(t,z,bg,fg):
        f=font(SANS,z);w=int(sum(f.getlength(c)-.03*z for c in t)+z*1.5);h=int(z*1.95);im=rr(w,h,h//2,bg);pt(ImageDraw.Draw(im),(w/2,h*.665),t,z,fg,anchor='ms');return spr(im)
    pos=[(300,640),(300,800),(300,960),(300,1120),(300,1280),(780,640),(780,800),(780,960),(780,1120),(780,1280)]
    main=sp('pm',lambda:pill('Блог',76,(17,17,19,255),(255,255,255)))
    ov=F.copy() if 0 else F
    for j,(x,y) in enumerate(pos):
        s=q-(t10-9)-j*1.3
        if s<=0:continue
        e=back(min(1,s/8),1.2);X,Y=540+(x-540)*e,400+(y-400)*e
        cv2.line(ov,(540,440),(int(X),int(Y)),(205,205,212),3,cv2.LINE_AA)
    for j,(x,y) in enumerate(pos):
        s=q-(t10-9)-j*1.3
        if s<=0:continue
        e=back(min(1,s/8),1.2);X,Y=540+(x-540)*e,400+(y-400)*e
        put(F,sp(('p',j),lambda:pill(T[j],46,(240,240,244,255),(17,17,19))),X,Y,.5+.5*min(1,e),min(1,s/3))
    s,o=pop(q,7);put(F,main,540,400,s*(1+.05*math.sin(min(1,max(0,(q-t10+9)/6))*math.pi)),o);return F
def redscene(i,a,b):
    q=i-a;bg=sp('red',lambda:None)
    if bg is None:
        yy,xx=np.mgrid[0:HH,0:W].astype(np.float32);r=np.exp(-(((xx-1010)/300)**2+((yy-420)/620)**2))*.95+np.exp(-(((xx-90)/260)**2+((yy-1500)/500)**2))*.28;r*=.82+.18*np.sin(xx/46+.5*np.sin(yy/300));bg=np.stack([r*18,r*14,r*128],2)+6;SP['red']=bg
    F=bg.copy();L=sp('L',lambda:spr(scripts()));H=L[1].shape[0];p=(b-a);u=q/p;y=(H-1750)*(1-(1-u)**2.1)
    M0=sp('lp',lambda:(L[0]*L[1][...,None],L[1]))
    w=1100;v=1750;src=np.float32([[0,y],[w,y],[w,y+v],[0,y+v]]);dst=np.float32([[330,60],[890,150],[1010,1900],[60,1990]]);M=cv2.getPerspectiveTransform(src,dst)
    vel=(H-1750)*2.1*(1-u)**1.1/p;n=max(1,min(9,int(vel/7)));R=0;A=0
    for j in range(n):
        Mj=M@np.float32([[1,0,0],[0,1,vel*(j/n-.5)*.7],[0,0,1]]) if n>1 else M;R=R+cv2.warpPerspective(M0[0],Mj,(W,HH),flags=cv2.INTER_LINEAR);A=A+cv2.warpPerspective(M0[1],Mj,(W,HH))
    R/=n;A=(A/n)[...,None];fade=np.clip(np.minimum(np.arange(HH)/420,(HH-np.arange(HH))/520),0,1)[:,None,None].astype(np.float32);op=min(1,(q+1)/6);fade=fade*(1-.8*np.exp(-((np.arange(HH)-960)/105.)**2))[:,None,None].astype(np.float32)
    return F*(1-A*fade*op)+R*fade*op*np.float32([.93,.93,1.0])
def strip():
    im=np.vstack([x[1][:, :756] for x in pickle.load(open('subs.pkl','rb'))]);return cv2.resize(im,(980,int(im.shape[0]*980/756)),interpolation=cv2.INTER_AREA).astype(np.float32)
def frame(cam,i,v1=False):
    s=S
    # 1 если бы мне пришлось
    if i<s['nach']:
        G=sp('g0',lambda:groups(seg(0,s['nach']),s['nach']))
        if v1:F=white();cap(F,G,i,960,100,BKT,0);return F
        F=face(cam,i,0,s['nach']);cap(F,G,i,CY);return F
    if i<s['ya1']:
        a=s['nach'];q=i-a;F=white();G=sp('g1',lambda:groups(seg(a,s['ya1']),s['ya1']));z0=at('нуля')-8-a
        if q<z0:n,fc='7 824',1.
        else:
            u=min(1,(q-z0)/9);n=f"{int(7824*(1-ease(u))):,}".replace(',',' ');fc=1.
        e=back(min(1,q/9),1.1);put(F,spr(profile(foll=n,fc=fc)),540,760+(1-e)*60,.9+.1*min(1,e),min(1,(q+1)/4));cap(F,G,i,1150,72,BKT,0,{'нуля':120});return F
    if i<s['perv']:
        F=white();G=sp('g2',lambda:groups([[w,f] for w,f in seg(s['ya1'],s['perv'])],s['perv']));cap(F,G,i,960,128,BKT,0);return F
    if i<s['nik']:
        a=s['perv'];F=face(cam,i,a,s['nik']);q=i-a;o=min(1,(q+1)/5);put(F,text('1. Оформил бы профиль',80,p=SER,shadow=12),540,CY-30,1+.10*(1-ease(q/9)),o,8*(1-ease(q/6)))
        G=sp('g3',lambda:groups(seg(at('вот',1),s['nik']),s['nik']));cap(F,G,i,CY+78);return F
    if i<s['vop']:
        a=s['nik'];q=i-a;F=white();im=at('имени');b0=next(f for w,f in W2 if w=='в' and f>at('имя'))
        n=max(0,min(1,(i-at('твое')+2)/(at('имя')-at('твое')+6)));nick='sikalievv'[:round(9*n)];nm='Ахмед | маркетинг, ИИ, продажи';z1=at('зовут');ch=at('чем')
        k=round(5*max(0,min(1,(i-at('тебя'))/(z1-at('тебя')+4)))) if i<ch else 5+round((len(nm)-5)*max(0,min(1,(i-ch)/(at('занимаешься')-ch+8))))
        e=ease(q/7);put(F,spr(profile(nick,nm[:k],'0',1.,'nick' if i<b0 else 'name')),540,760,.94+.06*e,min(1,(q+1)/3));G=sp('g4',lambda:groups(seg(a,s['vop']),s['vop']));cap(F,G,i,1150,72,BKT,0);return F
    if i<s['p1']:
        a=s['vop'];F=face(cam,i,a,s['p1'],1.12);t=at('три')-1
        if i<t:cap(F,sp('g5',lambda:groups(seg(a,t),t)),i,CY)
        else:
            q=i-t;put(F,text('3 строчки',150,p=SER,shadow=12),540,CY-10,1+.10*(1-ease(q/9)),min(1,(q+1)/5),9*(1-ease(q/7)))
        return F
    if i<s['vt']:
        F=white();L=[(s['p1'],at('миссия')-3,'1. Миссия',('🚀','Помогаю экспертам продавать через блог')),(s['p2'],at('результаты')-3,'2. Результаты',('👀','2 млн $ продаж через блоги клиентов')),(s['p3'],at('написать')-3,'3. Что написать в директ',('👇','Напиши «БЛОГ» в директ'))]
        for j,(a,t,h,l) in enumerate(L):
            if i>=a:
                q=i-a;e=ease(q/10);g=spr(line(*l)) if ('l',j) not in SP else SP['l',j];SP['l',j]=g;y=900+j*96;c=F[y-50:y+50].copy();put(F,g,560,y+(1-e)*58,1,e)
        cur=[l for l in L if i>=l[0]][-1];nx=next((l[0] for l in L if l[0]>i),9999);q=i-cur[0]
        if nx-i>3 or nx==9999:put(F,text(cur[2],74,BKT),540,770,*pop(q,6))
        return F
    if i<s['razb']:
        a=s['vt'];F=face(cam,i,a,s['razb']);cap(F,sp('g7',lambda:groups(seg(a,s['razb']),s['razb'])),i,CY,62,big={'Второе':120,'свою':62,'тему':120});return F
    if i<s['kazh']:
        F=topics(i,s['razb'],s['kazh']);cap(F,sp('g8',lambda:groups(seg(s['razb'],s['kazh']),s['kazh'])),i,1510,80,BKT,0,{'10':130});return F
    if i<s['inst']:
        F=black();cap(F,sp('g9',lambda:[[t.replace('каждый','каждую'),a,b] for t,a,b in groups(seg(s['kazh'],s['inst']),s['inst'])]),i,960,110,(255,255,255),0);return F
    if i<s['povt']:
        F=phones(i,s['inst']);cap(F,sp('g10',lambda:groups(seg(s['inst'],s['povt']),s['povt'])),i,1060,70,(255,255,255),0,{'миллиона':92});return F
    if i<s['potom']:
        a=s['povt'];F=face(cam,i,a,s['potom']);t=at('пятьдесят')-1
        if i<t:cap(F,sp('g11',lambda:groups(seg(a,t),t)),i,CY)
        else:
            q=i-t;n=round(1+49*ease(q/16));put(F,text(str(n),210,shadow=14),540,CY+50,*pop(q,6))
            if i>=at('роликов'):put(F,text('роликов',62,shadow=9),540,CY+192,*pop(i-at('роликов')))
        return F
    for k,nx,f in(('potom','huki',white),('huki','form',white),('form','temy',black),('temy','pros',white),('pros','vse',black)):
        if i<s[nx]:
            F=f();col=BKT if f is white else (255,255,255);cap(F,sp('g'+k,lambda:groups(seg(s[k],s[nx]),s[nx])),i,960,92 if k=='potom' else 130,col,0);return F
    if i<s['tret']:
        a=s['vse'];F=face(cam,i,a,s['tret'],1.10);cap(F,sp('g13',lambda:groups(seg(a,s['tret']),s['tret'])),i,CY,62,big={'изучил':138});return F
    if i<s['nap30']:
        q=i-s['tret'];F=black();put(F,text('Третье',150),540,1030,*pop(q,6))
        if q>=5:put(F,text('3',150),540,1030-152*back(min(1,(q-5)/7)),1,min(1,(q-4)/3))
        return F
    if i<s['dob']:
        a=s['nap30'];F=redscene(i,a,s['dob']);cap(F,sp('g15',lambda:groups(seg(a,s['dob']),s['dob'])),i,960,84,shadow=14,big={'30':190,'залётных':110});return F
    if i<s['chet']:
        a=s['dob'];F=face(cam,i,a,s['chet']);cap(F,sp('g16',lambda:groups(seg(a,s['chet']),s['chet'])),i,CY,62,big={'свой':120,'опыт':138});return F
    if i<s['napsl']:
        q=i-s['chet'];F=white();t=at('самое')-1
        if i<t:
            put(F,text('Четвёртое',150,BKT),540,900,*pop(q,6))
            if q>=7:put(F,text('4',150,BKT),540,900+156*back(min(1,(q-7)/7)),1,min(1,(q-6)/3))
        else:cap(F,sp('g17',lambda:groups(seg(t,s['napsl']),s['napsl'])),i,960,128,BKT,0)
        return F
    a=s['napsl'];pd=at('подписчиков')
    if s['nab']<=i<at('каждый',1):
        q=i-s['nab'];F=white();T=sp('strip',strip);n=at('каждый',1)-s['nab'];h=1180;u=q/n;y=(T.shape[0]-h-20)*(.06+.94*u**1.35)*.55;v=(T.shape[0])*.55/n*(.3+1.1*u);m=max(1,min(9,int(v/9)));R=0
        for j in range(m):
            o=int(min(T.shape[0]-h,y+v*j/m*.8));R=R+T[o:o+h]
        F[330:330+h,50:1030]=R/m;k=np.clip(np.minimum(np.arange(h)/90,(h-np.arange(h))/90),0,1)[:,None,None];F[330:330+h]=F[330:330+h]*k+254*(1-k)
        cap(F,sp('g19',lambda:groups(seg(s['nab'],at('каждый',1)),at('каждый',1))),i,1650,78,BKT,0,{'сотни':138,'подписчиков':112});return F
    za=1.06
    a2=a
    if i>=at('каждый',1):a2=at('каждый',1)
    elif i>=at('она'):a2=at('она');
    push=.05
    if i<at('она'):F=face(cam,i,a,at('она'),1.06,.05)
    elif i<at('каждый',1):F=cam.frame(i,1.20+.04*(i-a2)/max(1,s['nab']-a2))
    else:F=face(cam,i,a2,N,1.08,.03)
    G=sp('g18',lambda:groups(seg(a,s['blog']),s['blog']))
    if i<s['blog']:cap(F,G,i,CY,62)
    else:
        q=i-s['blog'];put(F,text('«БЛОГ»',176,p=SER,shadow=14),540,CY+32,1+.14*(1-ease(q/9)),min(1,(q+1)/5) if q<9 else 1,10*(1-ease(q/7)));cap(F,sp('g20',lambda:groups([w for w in W2 if w[1]>s['blog']+3],N)),i,CY+160,60)
    return F
def render(out,v1,a=0,b=N):
    cam=Cam('bB.mp4',np.load('tb.npy'),EDB);w=writer(out)
    for i in range(a,b):w.stdin.write(np.clip(frame(cam,i,v1)+.5,0,255).astype(np.uint8).tobytes())
    w.stdin.close();w.wait()
