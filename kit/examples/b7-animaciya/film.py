from eng import *
import json,sys
END=144.02
CROWD=[(52+34*cx,FY-52*r) for cx in range(9) for r in range(5)]           # рынок: 9×5
colp=lambda cx:[(52+34*cx,FY-52*r) for r in (4,3,2,1,0)]
ZL=1.15; zx=lambda x:HX+(x-HX)*ZL; LX=(500,464,428); DX=[254-21*i for i in range(8)]
G=[]                                                                       # все, кто купил: t0,x0,y0,k0,цвет
G+=[(4.25+.24*i,zx(x),FY,ZL,(INK,STONE)) for i,x in enumerate(LX)]
G+=[(17.75+.13*i,zx(DX[i]),FY,ZL,(RED,GREY)) for i in range(8)]
G+=[(36.3+.155*i,*q,1,(RED,GREY)) for i,q in enumerate(colp(8)+colp(7)+colp(6))]
G+=[(69.9+.15*i,*q,1,(RED,GREY)) for i,q in enumerate(colp(5)+colp(4)+colp(3))]
P4=[(60+34*i,FY) for i in range(8)]+[(77+34*i,FY-52) for i in range(7)]    # толпа с болью
G+=[(88.6+.15*i,*q,1,(RED,GREY)) for i,q in enumerate(P4[8:][::-1]+P4[:8][::-1])]
G+=[(118.25+.13*i,HX,FY,.9,(RED,RED)) for i in range(10)]
def pit(c,t,a=1):
    c.al=a; n=0
    for i,(t0,x,y,k,col) in enumerate(G):
        if t<t0: continue
        cc=(STONE,STONE) if i<3 else None
        if i>=56 and t-t0<.33: continue                                      # из реки сразу падают вниз
        if conv(c,t,t0,x,y,i,k,col): X,Y=slot(i); q=cl((t-t0-1.0)/.2); man(c,X,Y,.62,STONE if i<3 else RED,STONE if i<3 else RED); n+=1
        elif t-t0>.9: n+=0
    c.al=1; return n
HO=[(4.3,5.75),(17.8,19.75),(36.2,39.45),(69.8,72.95),(88.5,91.75),(118.0,120.3)]
def floor(c,t,a=1,sh=0):
    c.al=a; g=max((E(t,x-.15,.25)*(1-IO(t,y,.3)) for x,y in HO),default=0)*34
    c.line(0,FY+2,HX-g,FY+2,INK,5); c.line(HX+g,FY+2,W,FY+2,INK,5)
    if g>1: c.push(HX-g,FY+2,1,62*g/34); c.line(0,0,30,0,RED,5); c.pop(); c.push(HX+g,FY+2,1,-62*g/34); c.line(0,0,-30,0,RED,5); c.pop()
    c.rr(PX0-10,PB,266,6,3,INK); c.al=1
LV=[(-1,"Уже свои"),(9.95,"Сомневаются"),(19.0,"Ищут решение"),(75.2,"Знают только боль"),(93.2,"Не видят проблемы")]
def level(c,t,n,a=1):
    c.al=a; k=sum(t>=q[0] for q in LV)-1; e=E(t,LV[k][0],.4)
    c.txt("КТО ПЕРЕД ТОБОЙ",44,692,20,600,MID,1,"l",.8)
    c.txt(LV[k][1],44,729+8*(1-e),30,700,INK,e,"l")
    for i in range(5): on=1 if i<k else e if i==k else 0; c.rr(44+58*i,752,50,7,3.5,LG); (on>0) and c.rr(44+58*i,752,50*on,7,3.5,RED)
    c.txt("КУПИЛИ",44,793,20,600,MID,1,"l",.8); last=max([q[0]+1 for q in G if t>=q[0]+.95] or [-9]); b=1+.18*max(0,1-abs(t-last)/.18) if t-last<.2 else 1
    c.push(44,836,b); c.txt(str(n),0,0,38,700,INK,1,"l"); c.pop(); c.al=1
def slide(t,a,b,d=.55): return W*(1-E(t,a,d)) if t<b else -W*IO(t,b,d)
# ---------- 1–2. свои и сомневающиеся
def s1(c,t):
    dx=-W*IO(t,18.95,.6)
    if dx<=-W+1: return
    c.push(dx+HX,FY,ZL); c.c.translate(-HX,-FY)
    # стена сомнений оседает под весом доказательств
    dr=[12.55,13.7,14.5]; sink=sum(38*BK(t,q+.16,.35,2.2) for q in dr)+ (170-114)*IO(t,15.5,.7); sink+=230*IO(t,16.55,.95); top=FY-170+sink; stk=IO(t,15.5,.75)*190
    c.c.save(); c.c.clipRect(skia.Rect.MakeXYWH(-10,-100,W+20,FY+100)); wx=306
    c.rr(wx,top,84,200,6,INK); 
    if top<FY-40: c.push(wx+42,(top+FY)/2+6,1,-90); c.txt("СОМНЕНИЯ",0,5,17,700,"#ffffff",cl((FY-top-60)/60),"c",1.5); c.pop()
    BW,BH=146,66; bx=wx+42-BW/2
    for j,q in enumerate(dr):
        y1=top-BH*(j+1)-3*j
        if 11.0<t<q:
            k=BK(t,11.05+.13*j,.35)
            if k>0: pp=c.P(MID,cl(k),2.4); pp.setPathEffect(skia.DashPathEffect.Make([7,7],0)); c.c.drawRoundRect(skia.Rect.MakeXYWH(bx,y1,BW,BH),9,9,pp)
        if t<q-.3: continue
        y=y1-(1-cl((t-q+.3)/.3)**2)*420; c.rr(bx,y,BW,BH,9,RED if j==0 else "#ffffff" if j==1 else STONE); c.rr(bx,y,BW,BH,9,INK,1,2.4)
        if j==0: c.circ(bx+30,y+BH/2,16,"#ffffff"); c.path([(bx+25,y+BH/2-8),(bx+25,y+BH/2+8),(bx+38,y+BH/2)],RED,1,0,True); c.txt("В ДЕЛЕ",bx+94,y+BH/2+6.5,18.5,700,"#ffffff")
        if j==1:
            c.txt("ОТЗЫВЫ",bx+BW/2,y+51,17,700,INK)
            for u in range(5):
                k=BK(t,q+.12+u*.07,.25); X,Y=bx+27+23*u,y+21; k>0 and c.path([(X+math.cos(-math.pi/2+m*math.pi/5)*(9.5 if m%2==0 else 4.2)*k,Y+math.sin(-math.pi/2+m*math.pi/5)*(9.5 if m%2==0 else 4.2)*k) for m in range(10)],RED,1,0,True)
        if j==2:
            X,Y=bx+28,y+BH/2; p=skia.Path(); p.moveTo(X,Y-19); p.lineTo(X+15,Y-13); p.lineTo(X+15,Y+2); p.quadTo(X+14,Y+13,X,Y+20); p.quadTo(X-14,Y+13,X-15,Y+2); p.lineTo(X-15,Y-13); p.close(); c.c.drawPath(p,c.P(INK)); check(c,X,Y,15,cl((t-q-.2)/.3),"#ffffff",3.6); c.txt("ГАРАНТИЯ",bx+93,y+BH/2+5.5,15,700,INK)
    c.c.restore()
    for i in range(3):
        if t<G[i][0]: hop=abs(math.sin((t-2.0)*7+i))*7*IN(t,2.0,4.2,.3); man(c,LX[i],FY-hop,1,INK,STONE)
    for i in range(8):
        g=G[3+i]
        if t<g[0]:
            hd=mixc(GREY,RED,E(t,14.7+.1*i,.3)); sh=math.sin(t*16)*2.2*IN(t,8.6,9.9,.25); man(c,DX[i]+sh,FY,1,hd,GREY)
    # скидка: сработала на своих, на остальных нет
    if t<7.6:
        y=-120+(FY-74+120)*BK(t,-.3,.6,1.1); y-=IO(t,5.5,.8)*820; tag(c,598,y,1.3,RED,1,math.sin(t*3.2)*5*IN(t,.7,6,.5))
    if 7.35<t<10.6:
        y=-120+(FY-250+120)*BK(t,7.45,.5,1.1); q=cl((t-9.35)/.5); g=E(t,8.7,.5); yy=y+(FY+140-y)*q*q; c.c.save(); c.c.clipRect(skia.Rect.MakeXYWH(-100,-900,W+200,900+FY)); tag(c,168,yy,1.3,mixc(RED,GREY,g),1-cl((q-.8)/.2),math.sin(t*3.2)*5*(1-q)+60*q*q,rope=q<=0); c.c.restore()
    for i in range(3):                                                       # пустые места своих
        a=IN(t,6.3+.12*i,10.0,.35)
        if a>0:
            x=LX[i]; c.al=a; p=skia.Path(); p.moveTo(x-10,FY); p.lineTo(x-10,FY-15); p.arcTo(skia.Rect.MakeLTRB(x-10,FY-26,x+10,FY-6),180,180,False); p.lineTo(x+10,FY); pp=c.P(MID,1,1.8); pp.setPathEffect(skia.DashPathEffect.Make([4,5],0)); c.c.drawPath(p,pp); c.c.drawCircle(x,FY-37,7.6,pp); c.al=1
    c.pop()
# ---------- 3–9. рынок: обещание, копии, механизм
def board(c,x,y,k,gr=0,a=1,big=1,t=0,ri=0,w=252,h=196):
    """щит с обещанием; x — центр низа"""
    c.push(x,y,k); r=mixc(RED,"#B9BFC1",gr); ik=mixc(INK,"#8E9698",gr)
    c.rr(-86,-60,8,60,2,ik,a); c.rr(78,-60,8,60,2,ik,a); c.rr(-w/2,-60-h,w,h,14,r,a); c.txt("БОЛЬШОЕ",0,-60-h+66,31,700,"#ffffff",a,"c",.5); c.txt("ОБЕЩАНИЕ",0,-60-h+101,31,700,"#ffffff",a,"c",.5)
    q=ri; c.circ(0,-60-46,25*(1 if ri>=1 else max(.001,q)),"#ffffff",a) if q>0 else None
    if q>.3: check(c,0,-106,22,cl((q-.3)/.7),r,5.5,a)
    c.pop()
def machine(c,t,x,y,k,col,on,out,a=1,plate=0,pt=0):
    """стеклянный короб с шестернями: видно, за счёт чего работает"""
    c.push(x,y,k); w,h=262,250; e=out
    c.rr(-w/2,-h,w,h,12,"#ffffff",a*cl(e*2)); c.rr(-w/2+14,-h+14,w-28,h-74,7,mixc("#ffffff",INK,col),a*cl(e*2))
    p=skia.Path(); p.addRoundRect(skia.Rect.MakeXYWH(-w/2,-h,w,h),12,12); m=skia.PathMeasure(p,False); L=m.getLength(); d=skia.Path(); m.getSegment(0,L*cl(e),d,True); c.c.drawPath(d,c.P(INK,a,4))
    r=t*1.5*on
    if e>.4:
        g=a*cl((e-.4)/.4); c.c.save(); c.c.clipRect(skia.Rect.MakeXYWH(-w/2+14,-h+14,w-28,h-74)); o=skia.Paint(); wh=INK if col<.5 else "#ffffff"; bg=mixc("#ffffff",INK,col)
        gear(c,-46,-138,47,12,r,wh,g,.34,0,bg); gear(c,29,-181,33,9,-r*12/9+.2,mixc(GREY,RED,col),g,.34,0,bg); gear(c,52,-103,38,10,-r*12/10-.1,mixc(GREY,STONE,col),g,.34,0,bg); c.c.restore()
        # лента: серый вошёл — красный вышел
        c.rr(-w/2+14,-24,w-28,6,3,mixc(GREY,INK,col),g)
        for i in range(5):
            u=((t*on*.35+i/5)%1); X=-w/2+24+(w-48)*u; c.circ(X,-35,8,mixc(GREY,RED,cl((u-.45)/.1)*col),g*(1-IO(NOW[0],69.5,.35)+IO(NOW[0],73.2,.4)))
    if plate>0:
        y0=-h-26-(1-cl(plate))**2*330; c.rr(-104,y0-24,208,48,10,RED,a); c.rr(-104,y0-24,208,48,10,INK,a,3); c.txt("ТВОЙ МЕТОД",0,y0+9,26,700,"#ffffff",a); 
    c.pop()
def market(c,t):
    if t<18.9 or t>76.2: return
    dx=W*(1-E(t,18.95,.75)); dx-=0
    z=1-.47*IO(t,39.3,1.0)+.47*IO(t,50.5,1.1)                             # отъезд, когда щиты размножаются
    c.push(dx,0); c.c.save(); c.c.translate(28,FY); c.c.scale(z,z); c.c.translate(-28*1,-FY)
    fade=1-IO(t,74.3,.9); bel=E(t,33.2,1.6)*(1-IO(t,44.6,1.2))+IO(t,59.0,1.5)
    gone={(x,y):t0 for t0,x,y,_,_ in G[11:41]}
    for n,(x,y) in enumerate(CROWD):
        t0=gone.get((x,y),1e9)
        if t>=t0: continue
        b=cl(bel*1.6-(n%9)*.05-(n//9)*.05); hd=mixc(GREY,RED,b); bd=mixc(GREY,LG,IO(t,44.8,1.3)*(1-IO(t,59,1.2))); hd=mixc(hd,LG,IO(t,45.1,1.2)*(1-IO(t,59,1.2)))
        e=E(t,19.3+.012*n,.4); w=t*.9+n*.13 if t<20.2 else None; dim=1 if t0<1e9 or t<72.3 else 1-IO(t,72.6+.05*(n%5),1.5)*.65
        man(c,x-70*IO(t,74.4,1.0),y,1,hd,bd,e*fade*dim,w)
    # про тебя не слышали
    a=IN(t,20.3,24.0,.35)
    if a>0:
        k=BK(t,20.3,.45); c.al=a; c.push(HX-6,FY-0,k); c.rr(-62,-150,124,124,20,RED); c.txt("ТЫ",0,-70,52,700,"#ffffff"); c.pop()
        for j,(x,y) in enumerate(((86,330),(170,300),(262,336),(338,322))): k=BK(t,21.4+.16*j,.35); k>0 and (c.push(x,y+math.sin(t*3+j)*4,k),c.txt("?",0,14,58,700,INK),c.pop())
        c.al=1
    a=IN(t,24.0,28.6,.3)
    if a>0:                                                                 # ищут, чем решить проблему
        c.al=a; k=BK(t,24.1,.45); c.push(196,300,k); c.rr(-150,-62,300,96,22,INK); c.path([(-20,33),(14,33),(-8,58)],INK,1,0,True); c.txt("Чем это решить?",0,-3,33,600,"#ffffff"); c.pop()
        lx=478+82*math.cos(t*2.1); ly=470+54*math.sin(t*2.1*1.3); 
        for j in range(3):
            y=400+62*j; q=E(t,24.6+.25*j,.3); c.rr(424,y,226*q,46,10,LG if j!=1 or t<26.9 else mixc(LG,RED,E(t,26.9,.4))); 
        if t>27: check(c,628,485,15,cl((t-27)/.35),"#ffffff",5)
        c.circ(lx,ly,34,"#ffffff",.55); c.circ(lx,ly,34,INK,1,6); c.line(lx+25,ly+25,lx+52,ly+52,INK,9); c.al=1
    # бренд и скидка — рано
    if 28.4<t<32.6:
        for j,(q,x) in enumerate(((30.1,452),(30.95,604))):
            y=-140+(FY-190+140)*BK(t,q-.35,.45,1.2)-IO(t,31.75,.55)*760
            if j==0: c.line(x,-60,x,y-52,INK,1.6,.55); c.rr(x-66,y-52,132,104,16,INK); c.txt("БРЕНД",x,y+11,31,700,"#ffffff")
            else: tag(c,x,y+4,1.12,STONE)
            cross(c,x,y,58,cl((t-(31.35 if j else 30.55))/.3),RED,9)
    # большое обещание
    up=BK(t,32.55,.6,1.3); gr=IO(t,44.7,1.3)
    if up>0 and t<53:
        def fall(j): 
            q=cl((t-50.9-.09*j)/.7); return q*q
        c.c.save(); c.c.clipRect(skia.Rect.MakeXYWH(-50,-900,3000,900+FY)); 
        ri=cl((t-34.7)/.5)
        for j,(x,yy,q) in enumerate(((HX,0,0),(HX+276,0,40.35),(HX+552,0,40.75),(HX,-272,41.55),(HX+276,-272,42.3),(HX+552,-272,42.75),(HX,-544,43.3),(HX+276,-544,43.6),(HX+552,-544,43.9))):
            if j and t<q-.05: continue
            f=fall((j*5)%9); k=up if j==0 else BK(t,q-.05,.35); c.push(x,FY+yy+f*1500,1,f*(14 if j%2 else -11)); board(c,0,0,max(.001,k),gr,1,1,t,ri if j==0 else 1); c.pop()
        c.c.restore()
        if 34<t<39.4: a=IN(t,34.9,39.2,.3); rays(c,HX,FY-160,176+5*math.sin(t*6),204+5*math.sin(t*6),8,RED,a,5,-141,-39)
    c.c.restore()
    stamp(c,"ИСКУШЁННЫЙ РЫНОК",372,446,48.2,"") if False else None
    if 48.1<t<50.9: a=1-IO(t,50.5,.4); c.al=a; stamp_(c,"ИСКУШЁННЫЙ РЫНОК",360,470,t,48.25); c.al=1
    # механизм
    out=cl((t-53.0)/1.0)
    if out>0:
        col=IO(t,56.2,1.3)*(1-IO(t,72.7,1.4)); on=1; pl=E(t,62.35,.45) if t>62.35 else 0; k=1-.0; mt=min(t,73.6)
        yy=FY; bump=-6*IN(t,62.75,62.95,.08)
        if t>65.0:                                                          # похожие появляются и отпадают: такого больше нет
            for j,(x,y) in enumerate(((HX-196,250),(HX-318,330),(HX-196,410))): pass
        machine(c,mt,HX,yy-bump,k,col,on,out,1,pl)
        a=IN(t,64.4,72.4,.4); a>0 and rays(c,HX,FY-276,122+5*math.sin(t*6),150+5*math.sin(t*6),7,RED,a,5,-160,-20)
        for j,q in enumerate((66.6,67.3,68.0)):                              # чужие серые коробки не держатся
            if q<t<q+1.5:
                p=(t-q); k=BK(t,q,.3)*(1-IO(t,q+.85,.4)); 
                if k>0: c.push(92+104*j,300,.36*k); c.rr(-120,-120,240,240,18,"#ffffff"); c.rr(-120,-120,240,240,18,GREY,1,8); gear(c,0,0,66,10,0,GREY,1,.36,0,"#ffffff"); cross(c,0,0,90,cl((p-.4)/.25),INK,20); c.pop()
    c.pop()
def stamp_(c,text,x,y,t,t0,col=INK,size=40,rot=-5):
    p=cl((t-t0)/.2)
    if p<=0: return
    k=1.6-.6*(1-(1-p)**3); f=skia.Font(TF[700],size); w=f.measureText(text)+56; c.push(x,y,k,rot); c.rr(-w/2,-size*.95,w,size*1.9,12,col,p); c.txt(text,0,size*.36,size,700,"#ffffff",p); c.pop()
# ---------- 4. знают только боль
def cloudp(x,y,s):
    p=skia.Path(); 
    for dx,dy,r in ((-92,10,44),(-44,-22,56),(24,-34,62),(84,-2,48),(0,16,50)): p.addCircle(x+dx*s,y+dy*s,r*s)
    p.addRoundRect(skia.Rect.MakeXYWH(x-126*s,y+6*s,250*s,50*s),25*s,25*s); return skia.Simplify(p) or p
def pain(c,t):
    if t<75 or t>93.5: return
    dx=-W*(1-E(t,75.25,.9)); fx=0
    for i,(x,y) in enumerate(P4):
        t0=next(g[0] for g in G[41:56] if (g[1],g[2])==(x,y))
        if t>=t0: continue
        hurt=E(t,80.7,.4)*(1-IO(t,87.4,.7)); r=IO(t,87.9,.6); sh=math.sin(t*23+i*2)*1.3*hurt; w=t*.9+i*.17 if t<76.3 else None
        man(c,x+dx+sh,y+0,1,mixc(GREY,RED,r),GREY,1,w,rot=hurt*4*(-1)**i)
    # механизм им рано: уходит
    if 76.2<=t<84.6:
        o=IO(t,83.1,.8)*560; ap=1-.55*IO(t,76.2,.7)+.55*E(t,81.9,.4); machine(c,73.6,HX+o,FY,1,0,1,1,ap,1)
        a=IN(t,77.0,80.55,.3)
        if a>0:
            c.al=a
            for j,(x,y) in enumerate(((84,470),(196,450),(300,476))): k=BK(t,77.0+.18*j,.35); k>0 and (c.push(x,y+math.sin(t*3+j)*4,k),c.txt("?",0,14,52,700,INK),c.pop())
            c.al=1
        cross(c,HX+o,FY-125,92,cl((t-82.6)/.3),RED,12,1)
    q=BK(t,80.6,.55,1.3)
    if q>0:
        y=-200+(430+200)*q-IO(t,87.9,.8)*760; x=180; p=cloudp(x,y,1.0); c.c.drawPath(p,c.P(INK)); 
        for j in range(3):
            fl=max(0,math.sin(t*5+j*2.1)); X=x-70+66*j; Y=y+62; c.path([(X+8,Y),(X-8,Y+26),(X+4,Y+26),(X-6,Y+52)],RED,(.35+.65*fl)*(1-IO(t,87.6,.3)),5)
        c.txt("БОЛЬ",x,y+16,44,700,"#ffffff",1,"c",2)
        # описываешь боль точнее их самих: контур обводится, слова встают
        tr=cl((t-84.4)/3.0)
        if tr>0:
            m=skia.PathMeasure(p,False); L=m.getLength(); d=skia.Path(); m.getSegment(0,L*tr,d,True); c.c.drawPath(d,c.P(RED,1,7)); pos=m.getPosTan(L*tr)[0]; 
            if tr<1: c.circ(pos.x(),pos.y(),12,"#ffffff"); c.circ(pos.x(),pos.y(),12,RED,1,5)
    for j,(q,s) in enumerate(((84.75,"«Заявок нет»"),(85.75,"«Реклама не окупается»"),(86.8,"«Не пойму, что не так»"))):
        a=IN(t,q,88.6,.3)
        if a>0: k=E(t,q,.35); c.al=a; f=skia.Font(TF[600],25); w=f.measureText(s)+36; c.rr(676-w+40*(1-k),330+72*j,w,52,14,"#ffffff"); c.rr(676-w+40*(1-k),330+72*j,w,52,14,INK,1,2.4); c.txt(s,676-18+40*(1-k),364+72*j,25,600,INK,1,"r"); c.al=1
    a=IN(t,91.4,93.4,.25)
    if a>0:                                                                 # растёшь
        c.al=a
        for j in range(5): h=(40+j*j*13+22*j)*BK(t,91.45+.12*j,.4,1.2); c.rr(120+88*j,FY-h,66,h,8,RED if j==4 else INK)
        q=E(t,91.95,.6); A,B=(130,FY-120),(130+420*q,FY-120-270*q); q>.02 and c.line(*A,*B,RED,9); q>.2 and (c.push(*B,1,-32.7),c.path([(-22,-17),(6,0),(-22,17)],RED,1,9),c.pop()); c.al=1
# ---------- 5. самая большая группа
ROWS=[(FY-78*r) for r in range(6)]
def mass(c,t):
    if t<93.1 or t>114.3: return
    out=1-IO(t,113.6,.5); aw=(t-109.6)
    for r,y in enumerate(ROWS):
        e=E(t,93.4+.16*r,.5)*out
        if e<=0: continue
        if r: c.line(0,y+2,W,y+2,LG,2.5,e)
        v=(26 if r%2 else -26)*(1-IO(t,104,.8)*.8); n=17
        for i in range(n):
            x=((i*46+15*math.sin(i*12.9898+r*4.1)+v*(t-93)+W*3+46)%(n*46))-46+4; d=math.hypot(x-360,(y-FY+150)*1.1); em=E(t,109.8+d*.0042,.35) if t>109.6 else 0
            col=mixc(GREY if r==0 else "#C6CBCD",RED,em*.0); man(c,x,y,.92,mixc(col,RED,IO(t,111.6+d*.0016,.6)),col,e,t*.8+i*.21+r,0,em)
    # телефон: рекламу листают, историю — нет
    ph=E(t,99.5,.5)*(1-IO(t,108.9,.6))
    if ph>0:
        pw,phh=264,430; x0,y0=360-pw/2,FY-phh-8+(1-ph)*(phh+30); c.c.save(); c.c.clipRect(skia.Rect.MakeXYWH(0,0,W,FY)); c.rr(x0-10,y0-10,pw+20,phh+20,40,INK); c.rr(x0,y0,pw,phh,31,"#ffffff")
        c.c.save(); rr=skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x0,y0,pw,phh),31,31); c.c.clipRRect(rr,True)
        sw=[101.75,102.3,102.8]; pos=sum(IO(t,q,.38) for q in sw)+IO(t,104.6,.4)+IO(t,105.75,.4)+IO(t,107.2,.4)
        cards=[("КУПИ!","ad"),("−20%","ad"),("АКЦИЯ","ad"),("",""),("ИСТОРИЯ","book"),("СЕКРЕТ","lock"),("КЕМ ХОЧУ БЫТЬ","me")]
        for j,(s,kd) in enumerate(cards):
            yy=y0+(j-pos)*phh
            if yy>y0+phh or yy<y0-phh: continue
            X,Y=360,yy+phh/2
            if kd=="ad": c.rr(x0+14,yy+14,pw-28,phh-28,22,[LG,STONE,GREY][j]); c.txt(s,X,Y+4,52,700,INK); c.rr(X-70,Y+48,140,42,21,INK); c.txt("Купить",X,Y+76,23,600,"#ffffff")
            elif kd:
                c.rr(x0+14,yy+14,pw-28,phh-28,22,RED); c.txt(s,X,yy+phh-52,25 if len(s)>9 else 34,700,"#ffffff"); w="#ffffff"
                if kd=="book":
                    for sg in (-1,1): p=skia.Path(); p.moveTo(X,Y-62); p.quadTo(X+sg*42,Y-88,X+sg*88,Y-70); p.lineTo(X+sg*88,Y+36); p.quadTo(X+sg*42,Y+18,X,Y+44); p.close(); c.c.drawPath(p,c.P(w)); [c.line(X+sg*20,Y-40+24*u,X+sg*70,Y-46+24*u,RED,4,.7) for u in range(3)]
                    c.line(X,Y-62,X,Y+44,RED,4)
                if kd=="lock": op=E(t,106.35,.4); c.push(X-34,Y-34,1,-26*op); p=skia.Path(); p.moveTo(0,6); p.lineTo(0,-26); p.arcTo(skia.Rect.MakeLTRB(0,-60,68,8),180,180,False); p.lineTo(68,6-20*op); c.c.drawPath(p,c.P(w,1,13)); c.pop(); c.rr(X-56,Y-34,112,88,16,w); c.circ(X,Y+2,12,RED); c.rr(X-5,Y+4,10,28,4,RED)
                if kd=="me": man(c,X,Y+56,3.0,w,w); k=BK(t,107.75,.4); k>0 and (c.push(X,Y-84,k),c.path([(-32,8),(-36,-26),(-15,-9),(0,-34),(15,-9),(36,-26),(32,8)],STONE,1,0,True),c.pop())
        c.c.restore()
        for q in sw:                                                        # палец смахивает
            u=(t-q)/.42
            if -.25<u<1: yy=y0+phh*.78-phh*.55*cl(u); a=cl((u+.25)*5)*cl((1-u)*4); c.circ(360+54,yy,24,INK,a*.35); c.circ(360+54,yy,24,INK,a,4)
        c.c.restore()
    if 112.75<t: c.al=out; stamp_(c,"ХОЛОДНЫЙ РЫНОК",360,400,t,112.95); c.al=1
# ---------- вода и река
RV=skia.Path(); RV.moveTo(-60,250); RV.cubicTo(120,190,250,330,390,290); RV.cubicTo(560,240,690,250,640,370); RV.cubicTo(600,470,330,380,220,450); RV.cubicTo(110,525,240,610,430,560); RV.cubicTo(520,536,HX,560,HX,FY+6)
RM=skia.PathMeasure(RV,False); RL=RM.getLength()
def river(c,t):
    if t<113.7 or t>121: return
    a=IN(t,114.0,117.2,.35)
    if a>0:
        c.al=a; x=360; k=BK(t,114.1,.45); c.push(x,330,k); c.rr(-92,-62,120,34,8,INK); c.rr(2,-62,36,66,10,INK); c.rr(-52,-94,14,34,3,INK); c.rr(-78,-104,66,14,7,RED); c.rr(-112,-74,24,58,6,INK); c.pop()
        d=((t-114.7)*.9)%1; dp=lambda y,al:(lambda p:(p.moveTo(x+20,y-24),p.cubicTo(x+40,y+4,x+36,y+20,x+20,y+20),p.cubicTo(x+4,y+20,x,y+4,x+20,y-24),p)[-1])(skia.Path())
        pp=c.P(MID,1,3); pp.setPathEffect(skia.DashPathEffect.Make([6,7],0)); c.c.drawPath(dp(400,1),pp)
        c.push(x+20,560); c.path([(-86,-66),(-66,66),(66,66),(86,-66)],INK,1,6); c.txt("ПУСТО",0,20,28,700,MID,E(t,115.6,.4)); c.pop(); cross(c,x+20,402,36,cl((t-116.2)/.3),RED,9); c.al=1
    q=IO(t,117.35,1.25)
    if q>0:
        a=1-IO(t,120.05,.45); c.al=a; d=skia.Path(); RM.getSegment(0,RL*q,d,True); c.c.drawPath(d,c.P(INK,1,58,False)); d2=skia.Path(); RM.getSegment(0,RL*q,d2,True); c.c.drawPath(d2,c.P(RED,1,46,False))
        for j,o in enumerate((-11,2,13)):
            p=c.P("#ffffff",.38,2.6); p.setPathEffect(skia.DashPathEffect.Make([34,46],-(t*150+j*31))); d3=skia.Path(); RM.getSegment(0,RL*q,d3,True); c.c.save(); c.c.translate(0,o); c.c.drawPath(d3,p); c.c.restore()
        for i in range(16):
            u=((t-117.4)*.42-i*.062)
            if 0<u<min(q,.985): pt,tn=RM.getPosTan(RL*u); man(c,pt.x(),pt.y()+13,.72,"#ffffff","#ffffff",1,None,math.sin(t*4+i)*7)
        c.al=1
# ---------- правило: три пары
def rule(c,t):
    if t<120 or t>133: return
    out=IO(t,132.3,.5); c.push(-W*out); rows=((120.45,"ХУК",122.95,"что он знает"),(123.65,"МЕХАНИЗМ",125.6,"что он слышал"),(126.75,"ОБЕЩАНИЕ",128.9,"чего он хочет"))
    fin=IO(t,130.0,.5)
    for j,(a,s,b,s2) in enumerate(rows):
        e=E(t,a,.45)
        if e<=0: continue
        y=300+j*158+ -0*fin; q=E(t,b-.35,.35); gap=15*(1-q); xl=44-420*(1-e); h=112; mid=332
        k=mixc(INK,RED,fin); p=skia.Path(); p.addRoundRect(skia.Rect.MakeXYWH(xl,y,mid-44,h),18,18); p.addCircle(xl+mid-44,y+h/2,21); c.c.drawPath(p,c.P(k)); c.txt(s,xl+(mid-44)/2,y+h/2+12,33,700,"#ffffff")
        x2=mid+gap+400*(1-E(t,a+.55,.45)); r2=skia.Path(); r2.addRoundRect(skia.Rect.MakeXYWH(x2,y,676-mid,h),18,18); hole=skia.Path(); hole.addCircle(x2,y+h/2,22.5); r2=skia.Op(r2,hole,skia.PathOp.kDifference_PathOp); c.c.drawPath(r2,c.P("#ffffff")); c.c.drawPath(r2,c.P(k,1,3)); c.txt(s2,x2+(676-mid)/2+10,y+h/2+10,31,600,INK)
        z=(t-b+.02)/.35
        if 0<z<1: rays(c,mid,y+h/2,64+20*z,84+26*z,10,RED,1-z,5,0,324)
    if t>131.2: stamp_(c,"СИЛЬНАЯ РЕКЛАМА",360,220,t,131.45,INK,42,-3)
    c.pop()
# ---------- концовка: КЛИЕНТЫ
def cta(c,t):
    if t<132.4: return
    a=min(E(t,132.6,.35),1-IO(t,135.42,.26))
    if a>0:
        c.al=a; 
        for i in range(5):
            x=180+90*i; g=IO(t,133.5+.22*i,.45); man(c,x,560,2.0,mixc(RED,LG,g),mixc(RED,LG,g),1-g); p=skia.Path(); k=2.0; p.moveTo(x-10*k,560); p.lineTo(x-10*k,560-15*k); p.arcTo(skia.Rect.MakeLTRB(x-10*k,560-26*k,x+10*k,560-6*k),180,180,False); p.lineTo(x+10*k,560); pp=c.P(MID,g,2.4); pp.setPathEffect(skia.DashPathEffect.Make([6,7],0)); c.c.drawPath(p,pp); c.c.drawCircle(x,560-37*k,7.6*k,pp)
        c.line(110,566,610,566,INK,5); c.txt("тёплые клиенты",360,420,30,600,MID); c.al=1
    a=min(cl((t-135.7)/.25),cl((138.25-t)/.25))
    if a>0:                                                                 # поле комментария
        e=E(t,135.7,.45); y=520+80*(1-e); c.al=a; c.txt("КОММЕНТАРИИ",360,y-88,24,600,MID,1,"c",1.2); c.rr(50,y-48,620,104,52,"#ffffff"); c.rr(50,y-48,620,104,52,INK,1,3.4); w="КЛИЕНТЫ"; n=int(cl((t-136.5)/.75)*len(w)+.001)
        c.circ(104,y+4,31,INK); man(c,104,y+27,.98,"#ffffff","#ffffff"); m=c.txt(w[:n],156,y+19,46,700,INK,1,"l",.5) if n else 0; (t*2.4%1<.55 and n<len(w)) and c.rr(160+m,y-20,4,48,2,RED); s=IO(t,137.3,.3); k=1+.18*IN(t,137.55,137.85,.12); c.push(616,y+4,k); c.circ(0,0,36,mixc(LG,RED,s)); c.path([(0,15),(0,-14)],"#ffffff",1,6); c.path([(-12,-3),(0,-15),(12,-3)],"#ffffff",1,6); c.pop(); c.al=1
    if t>138.1:                                                             # диагностика
        e=E(t,138.25,.5); y=236+90*(1-e); c.al=e; c.rr(74,y,572,480,30,"#ffffff"); c.rr(74,y,572,480,30,INK,1,3.4); c.txt("Бесплатная диагностика",110,y+66,34,700,INK,1,"l")
        pt=IO(t,140.4,1.0); c.rr(110,y+88,150,42,21,LG); c.rr(110,y+88,max(42,150*pt),42,21,RED,cl(pt*6)); c.txt("3 минуты",185,y+116,22,600,mixc(INK,"#ffffff",pt)); st=(("Увидели",1.),("Написали",.74),("Дошли до цены",.52),("Купили",.17))
        lk=E(t,142.0,.4)
        for j,(s,v) in enumerate(st):
            yy=y+162+72*j; q=E(t,138.7+.16*j,.5); hot=j==3; c.rr(110,yy,500*v*q,52,11,mixc(INK if j!=3 else INK,RED,lk if hot else 0)); c.txt(s,128 if v>.3 else 110+500*v+16,yy+34,24,600,"#ffffff" if v>.3 else INK,q,"l")
        if lk>0: xx=110+500*.17; yy=y+162+72*3; pu=1+.05*math.sin(t*9); c.push(500,yy+26,BK(t,142.1,.4)*pu); c.rr(-104,-27,208,54,27,RED); c.txt("теряешь тут",0,9,25,700,"#ffffff"); c.pop()
        c.al=1
CAP=json.load(open("cap.json")); CAP[0][0]=-1
def caption(c,t):
    q=[x for x in CAP if x[0]<=t]
    if not q: return
    a,l1,b,l2=q[-1]; one=not l1 or not l2; Y=982
    if l1: e=cl((t-a)/.14); c.txt(l1,360,Y+(20 if not l2 else 0),31,400,"#2b2e30",e)
    if l2 and t>=b:
        e=cl((t-b)/.14); z=37; w=skia.Font(TF[700],z).measureText(l2)-.4*len(l2); z=min(z,z*556/w); c.txt(l2,360,Y+(20 if not l1 else 43),z,700,INK,e,"c",-.4)
CA,CB=66.02,66.27; T2=lambda t:t if t<CA else t+CB-CA                      # время голоса до выреза
def frame(cv,t):
    tc=T2(t); t=t+(CB-CA)*IO(t,CA-2.2,4.4); NOW[0]=t
    cv.clear(hexc(BG)); cv.save(); cv.scale(1.5,1.5); c=C(cv)
    hud=1-IO(t,120.05,.45)
    s1(c,t); market(c,t); pain(c,t); mass(c,t); river(c,t)
    if hud>0: floor(c,t,hud); n=pit(c,t,hud); level(c,t,n,hud)
    rule(c,t); cta(c,t); caption(c,tc); cv.restore()
if __name__=="__main__":
    import subprocess
    s=skia.Surface(1080,1920)
    def grab(t): frame(s.getCanvas(),t); return s.toarray(colorType=skia.kBGRA_8888_ColorType)[...,:3]
    if sys.argv[1]=="still":
        import cv2; T=[float(x) for x in sys.argv[2].split(",")]; I=[cv2.resize(grab(t),(360,640),interpolation=cv2.INTER_AREA) for t in T]; n=int(sys.argv[4]) if len(sys.argv)>4 else 8
        I+=[np.full_like(I[0],255)]*((-len(I))%n); cv2.imwrite(sys.argv[3],np.vstack([np.hstack(I[i:i+n]) for i in range(0,len(I),n)]))
    else:
        a,b,o=int(sys.argv[2]),int(sys.argv[3]),sys.argv[4]; p=subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","bgr24","-s","1080x1920","-r","30","-i","-","-vf","scale=out_color_matrix=bt709:out_range=tv","-c:v","libx264","-crf","16","-preset","veryfast","-tune","animation","-threads","1","-pix_fmt","yuv420p","-colorspace","bt709","-color_primaries","bt709","-color_trc","bt709",o],stdin=subprocess.PIPE)
        for n in range(a,b): p.stdin.write(np.ascontiguousarray(grab((n+.5)/30)).tobytes())
        p.stdin.close(); p.wait(); print("ok",o)
