PLANS=[(0,1.06,1.085),(ws(10),1.06,1.085),(J[1],1.195,1.21),(J[2],1.08,1.09),(J[4],1.06,1.085),(J[5],1.12,1.13),(J[6],1.06,1.085),(J[7],1.195,1.21),(J[8],1.06,1.085),(J[9],1.195,1.21),(J[10],1.06,1.085),(J[11],1.195,1.21),(J[13],1.06,1.085),(J[18],1.06,1.085),(J[19],1.195,1.21),(J[20],1.06,1.085),(J[21],1.195,1.21),(J[22],1.06,1.085),(J[23],1.195,1.21),(J[25],1.06,1.085),(J[26],1.195,1.21),(J[27],1.06,1.085)]
CY0=790
# (слово с, по, стиль[, текст]); W белое, L лайм, B/b крупное лайм/белое, t тонкое
CAP=[(16,18,"W"),(19,19,"W"),(20,20,"L"),(21,22,"L"),(23,24,"L"),(25,25,"L"),
(29,30,"t"),(31,31,"t"),(32,32,"t"),(33,34,"t"),(35,35,"b"),(36,37,"W"),
(41,41,"W"),(42,42,"L"),(43,44,"W"),(45,45,"W"),(46,46,"L"),(47,47,"W"),(48,48,"W"),(49,50,"W"),(51,51,"W"),(52,52,"L"),(53,53,"W"),(54,54,"L"),(55,55,"L"),
(56,57,"W"),(58,59,"W"),(60,60,"W"),(61,61,"B"),(62,63,"W"),(64,65,"W"),(66,66,"B"),(67,68,"W"),(69,69,"W"),(70,70,"b"),(71,71,"W"),(72,72,"B"),(73,73,"W"),(74,74,"W"),(75,76,"W"),(77,78,"W"),(79,80,"W"),(81,81,"W"),(82,82,"L"),
(83,84,"W"),(85,85,"W"),(86,87,"L"),(88,88,"W"),(89,89,"B"),(90,91,"W"),(92,93,"W"),(94,94,"W"),(95,95,"W"),(96,96,"B"),(97,98,"W"),(99,99,"W"),(100,100,"L"),
(108,109,"W"),(110,110,"W"),(111,112,"L"),(113,113,"W"),(114,114,"W"),(115,115,"L"),(116,117,"W"),(118,119,"L","не довольна"),(120,120,"W"),(121,122,"W"),(123,123,"W"),(124,125,"W"),
(130,131,"W"),(132,132,"W"),(133,133,"W"),(134,134,"W"),(135,135,"L"),(136,136,"L"),(137,138,"B"),(139,141,"W"),(142,142,"W"),(143,144,"W"),(145,145,"B"),(146,147,"W"),(148,148,"L"),(149,150,"W"),(151,151,"W"),(152,152,"L"),
(153,154,"W"),(155,156,"W"),(157,157,"W"),(158,159,"W"),(160,160,"L","объём"),(161,162,"W"),(163,163,"L"),(164,164,"W"),(165,165,"W"),(166,166,"W"),
(168,169,"W"),(170,170,"W"),(171,172,"W"),(173,173,"W"),(174,174,"L"),(175,175,"L"),(176,177,"W"),(178,178,"W"),(179,179,"W"),(180,181,"L"),(182,182,"W"),(183,184,"W"),(185,185,"W"),(186,186,"W"),
(187,189,"W"),(190,191,"W"),(192,192,"W"),(193,194,"W"),(195,195,"W"),(196,196,"W"),(197,197,"L"),(198,198,"L"),(199,200,"L"),
(209,210,"W"),(211,211,"W"),(212,212,"L"),(213,214,"W"),(215,216,"L","всё нет"),(217,217,"W"),
(222,223,"W"),(224,224,"W"),(225,225,"L"),(226,226,"W"),(227,228,"L"),(229,229,"W"),(230,231,"W"),(232,232,"W"),(233,233,"B")]
ST={"W":(BD,56,WH),"L":(BD,72,LIME),"B":(BD,96,LIME),"b":(BD,82,WH),"t":(TH,50,WH)}
CS=[ws(c[0]) for c in CAP]; TX=[c[3] if len(c)>3 else " ".join(WD[i]["w"] for i in range(c[0],c[1]+1)) for c in CAP]
# где слово-титр не работает (своя графика)
OWN=[(0,ws(16)),(ws(26),ws(29)),(ws(38),J[4]),(ws(101),J[11]),(ws(126),ws(130)),(ws(167),J[20]),(ws(201),J[25]),(ws(218),ws(222))]
inn=lambda n,a,b:a<=n<b
def ease(u): u=min(max(u,0),1); return 1-(1-u)**3
BR=np.load("pin/brain.npy").astype(np.float32); BR=np.stack([cv2.GaussianBlur(cv2.resize(b,(426,462),interpolation=cv2.INTER_CUBIC),(0,0),1.1) for b in BR])
def brain(n,a,b,inv):
    u=(n-a)/(b-a); s=14+31*u; i=int(s); q=BR[i]*(1-(s-i))+BR[i+1]*(s-i); w=round((372+26*u)*S); g=cv2.resize(q,(w,int(w*462/426)),interpolation=cv2.INTER_CUBIC); m=np.clip((252-g)/215,0,1)
    if inv: im=np.full((H,W,3),244,np.uint8); c=244*(1-m*.92)[...,None]*np.float32((1,1,1))
    else: im=np.full((H,W,3),(10,9,10),np.uint8); m=m**1.05; c=np.float32((10,9,10))+m[...,None]*np.float32((60,225,186))+(np.clip(m-.72,0,1)*2.2)[...,None]*np.float32((90,20,60))
    y,x=int(500*S-g.shape[0]/2),int(W/2-w/2); im[y:y+g.shape[0],x:x+w]=np.clip(c,0,255).astype(np.uint8); return im
PH=[(7,7,"mb_4",(1068,1060,1230),"МистерБист"),(8,8,"gv_0",(376,470,560),"Гари Вайнерчук"),(9,9,"hz_2",(376,345,380),"Алекс Хормози")]
c2=cv2.VideoCapture("/home/claude/edit/b4/src.mp4"); _q=[-9]
def selfie(k):
    s=C2A+k
    if s!=_q[0]+1: c2.set(1,s)
    f=c2.read()[1]; _q[0]=s; return f
C2A=1690
CW,CH,CTOP=440,782,234
def cardv(im,f,u0):
    w,h=round(CW*S),round(CH*S); x,y=round((720-CW)/2*S),round((CTOP+(1-ease(u0))*46)*S); f=cv2.resize(f,(w,h),interpolation=cv2.INTER_CUBIC if f.shape[1]<w else cv2.INTER_AREA); m=rr(w,h,round(14*S))*ease(u0*1.3); q=im[y:y+h,x:x+w]; q[:]=(q*(1-m)+f*m).astype(np.uint8)
def draw(n):
    if inn(n,ws(3),ws(7)): return brain(n,ws(3),ws(7),inn(n,ws(4),ws(4)+9))
    for a,b,nm,(cx,cy,w),_ in PH:
        A,B=ws(a),ws(b+1)
        if inn(n,A,B): return (gray(still(nm,cx,cy,w,(n-A)/20))*.88).astype(np.uint8)
    if inn(n,J[3],J[4]):
        u=(n-J[3])/(J[4]-J[3]); return cv2.multiply(still("pf_13b",1800,2000,2240,u,.08),VG3*1.12,dtype=cv2.CV_8U)
    if inn(n,ws(70),ws(73)):
        return cv2.multiply(still("cr_4",1406,2110,2370,(n-ws(70))/(ws(73)-ws(70)),.07),VG3*1.1,dtype=cv2.CV_8U)
    if inn(n,ws(101),J[11]):   # подписчики не растут: линия рисуется и стоит
        im=DARK.copy(); u=ease((n-ws(101))/22); X=np.linspace(110,610,240); Y=560+5*np.sin(X/19)*np.sin(X/47); k=max(2,int(len(X)*u)); p=np.int32(np.stack([X,Y],1)[:k]*S*16)
        for g in range(4): yy=int((380+g*120)*S); im[yy:yy+2,int(100*S):int(620*S)]=(44,42,46)
        cv2.polylines(im,[p],False,LIME,int(5*S),cv2.LINE_AA,4); c=(int(p[-1][0]),int(p[-1][1])); cv2.circle(im,c,int(10*S*16),LIME,-1,cv2.LINE_AA,4); return im
    if inn(n,ws(126),ws(130)): return DARK.copy()
    for nm,A,B,first in (("ph_studio",ws(130),ws(139),1),("ph_zakat",ws(139),ws(146),0),("ph_ipad",ws(146),J[18],0)):   # только неподвижные кадры: говорящее лицо спорит с голосом
        if inn(n,A,B):
            u=(n-A)/(B-A); i=pic(nm); im=DARK.copy(); z=1/(1+.07*u); h,w=i.shape[:2]; f=cv2.warpAffine(i,np.float32([[1/z,0,(w-w/z)/2],[0,1/z,(h-h/z)/2]]),(w,h),flags=cv2.INTER_CUBIC); cardv(im,f,(n-A)/9 if first else 1); return im
    im=head(n)
    if inn(n,ws(201),J[25]): im=cv2.multiply(im,(1-.28*ease((n-ws(201))/10),)*3+(0,),dtype=cv2.CV_8U)
    return im
def titles(im,n):
    P=lambda t,*a,**k:put(im,txt(t,*a,**k))
    if n<ws(3):
        x=0; it=[WD[i]["w"] for i in range(3)]; w=[width(t,BD,50,-.03)+21 for t in it]; x=360-(sum(w)+10)/2
        for i,t in enumerate(it):
            if n>=ws(i): plate(im,t,0,CY0,50,x)
            x+=w[i]+5
        return im
    if inn(n,ws(3),ws(7)):
        inv=inn(n,ws(4),ws(4)+9); col=(28,26,28) if inv else WH
        for i,(t,cx,cy) in {3:("идеальное",250,322),4:("сочетание",496,600),5:("в психологии",268,716)}.items():
            k=n-ws(i)
            if k>=0 and inv:
                y,o,_,_,_=txt(t,BD,60,cx,cy,col,0); g=np.clip(cv2.GaussianBlur(o[...,0],(0,0),6)*2.6,0,1)[...,None]*.85; r=im[y:y+len(o)]; r[:]=(r*(1-g)+244*g).astype(np.uint8)
            if k>=0: put(im,txt(t,BD,60,cx,cy,col,0 if inv else .75,bl=(5,2.4,1)[k] if k<3 else 0),(.45,.75,.92)[k] if k<3 else 1)
        return im
    for a,b,_,_,nm in PH:
        if inn(n,ws(a),ws(b+1)): plate(im,WD[a]["w"].upper(),360,CY0,60); P(nm,TH,30,360,CY0+66,WH,.8); return im
    if inn(n,ws(10),ws(16)):
        t=" ".join(WD[i]["w"] for i in range(10,13) if n>=ws(i)); x=360-width("это нереально высокая",BD,30,-.03)/2; P(t,BD,30,x,738,WH,.6,"l")
        sz=104; w=width("ПЛАНКА",BD,sz,-.03); x=360-w/2
        if n>=ws(13): P("ПЛАНКА",BD,sz,x,806,LIME,.45,"l")
        if n>=ws(14): P("И",BD,sz,x,892,LIME,.45,"l")
        if n>=ws(15): P("ВКУС",BD,sz,x+w-width("ВКУС",BD,sz,-.03),892,LIME,.45,"l")
        return im
    if inn(n,ws(26),ws(29)):
        P("и вот",BD,102,280,772,WH,.5)
        if n>=ws(28): P("почему",BD,102,376,852,WH,.5)
        k=n-ws(28)-5
        if k>=0: 
            for g in range(3): 
                if k>=g*3: P(".",BD,102,376+width("почему",BD,102,-.03)/2+3+g*24,852,LIME,.4,"l")
        return im
    if inn(n,ws(38),J[4]):
        P("сойдёшь",BD,116,350,770,WH,.7)
        if n>=ws(39): P("с ума",BD,116,392,862,LIME,.7)
        return im
    if inn(n,ws(101),J[11]):
        P("ничего" if n<ws(102) else "не меняется" if n<ws(104) else "и подписчики" if n<ws(106) else "не растут",BD,56 if n<ws(102) or inn(n,ws(104),ws(106)) else 82,360,CY0,WH if n<ws(102) or inn(n,ws(104),ws(106)) else LIME,0); return im
    if inn(n,ws(126),ws(130)):
        P("если ты" if n<ws(128) else "так" if n<ws(129) else "сможешь",BD,72 if not inn(n,ws(128),ws(129)) else 120,360,640,LIME if inn(n,ws(128),ws(129)) else WH,0); return im
    if inn(n,ws(167),J[20]):
        P("сверх-",BD,112,300,768,LIME,.5)
        if n>=ws(167)+7: P("человеческим",BD,88,360,856,LIME,.5)
        return im
    if inn(n,ws(201),J[25]):
        for i,t,cx,cy in ((202,"у тебя,",322,756),(204,"друг мой,",376,841),(206,"есть",300,926),(207,"то самое.",384,1011)):
            if n>=ws(i): P(t,BD,104,cx,cy,LIME,.55)
        return im
    if inn(n,ws(218),ws(222)):
        k=n-ws(218); y=CY0-40+(1-ease(k/7))*18; a=1; box(im,85,y,550,84,42,(250,250,250),a)
        t="БЛОГ"[:max(0,min(4,(n-ws(219))//2+1))] if n>=ws(219) else ""
        if t: P(t,BD,46,122,y+46,INK,0,"l")
        else: put(im,txt("Комментарий…",TH,36,122,round(y+42),(150,146,148),0,"l"),a)
        X=int((85+550-42)*S); Y=int((y+42)*S); cv2.circle(im,(X,Y),int(31*S),LIME,-1,cv2.LINE_AA); q=int(11*S); cv2.polylines(im,[np.int32([[X-q,Y-1],[X,Y-q-1],[X+q,Y-1]])],False,INK,int(5*S),cv2.LINE_AA); cv2.line(im,(X,Y-q),(X,Y+q+2),INK,int(5*S),cv2.LINE_AA)
        return im
    c=[i for i,s in enumerate(CS) if s<=n]
    if c:
        i=c[-1]; f,sz,col=ST[CAP[i][2]]; thin=CAP[i][2]=="t"; P(TX[i],f,sz,360,846 if inn(n,ws(130),J[18]) else 520 if inn(n,ws(70),ws(73)) else CY0,col,.75 if inn(n,ws(130),J[18]) or thin else .5)
    return im
