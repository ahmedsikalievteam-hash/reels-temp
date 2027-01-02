# экраны телефонов и списки — как настоящая запись экрана в референсе (ролики — Ахмеда)
from eng import *
import math
I='/usr/share/fonts/opentype/inter/Inter-'
R_,M_,B_=I+'Regular.otf',I+'Medium.otf',I+'SemiBold.otf'
F_=sorted(glob.glob('th2/*.jpg'))
IGG=[76,109,24,88,36,52,110,84,93,28,80,111,61,120,39,100,37,44,85,62,77,53,47,104,54,82,96,16,112,45]
TTG=[62,77,53,24,109,86,88,54]
ease5=lambda x:1-(1-min(1,max(0,x)))**4
smooth=lambda x:(lambda t:t*t*(3-2*t))(min(1,max(0,x)))
def tx(d,x,y,t,z,c,f=R_,a='ls'):d.text((x,y),t,font=font(f,int(z)),fill=c,anchor=a)
SCW,SCH=644,1330      # экран айфона в 2x
def sbar(d,c):
    pass
def icon(d,k,x,y,s,c,w=4):
    if k=='lupa':d.ellipse((x-s*.6,y-s*.6,x+s*.3,y+s*.3),outline=c,width=w);d.line((x+s*.25,y+s*.25,x+s*.65,y+s*.65),fill=c,width=w)
    if k=='back':d.line([(x+s*.3,y-s*.6),(x-s*.3,y),(x+s*.3,y+s*.6)],fill=c,width=w,joint='curve')
    if k=='heart':
        P=[]
        for t in np.linspace(0,2*np.pi,40):P.append((x+s*.62*(np.sin(t)**3),y-s*.045*(13*np.cos(t)-5*np.cos(2*t)-2*np.cos(3*t)-np.cos(4*t))))
        d.polygon(P,outline=c if w else None,fill=None if w else c,width=w or 1)
    if k=='comm':d.ellipse((x-s*.6,y-s*.6,x+s*.6,y+s*.6),outline=c,width=w);d.line([(x+s*.3,y+s*.5),(x+s*.66,y+s*.66),(x+s*.52,y+s*.25)],fill=c,width=w,joint='curve')
    if k=='send':d.polygon([(x-s*.65,y-s*.5),(x+s*.65,y-s*.6),(x+s*.05,y+s*.65),(x-s*.12,y+s*.05)],outline=c,width=w)
    if k=='save':
        P=[(x-s*.45,y-s*.62),(x+s*.45,y-s*.62),(x+s*.45,y+s*.62),(x,y+s*.2),(x-s*.45,y+s*.62)];d.polygon(P,outline=c if w else None,fill=None if w else c,width=w or 1)
    if k=='dots':
        for j in(-1,0,1):d.ellipse((x+j*s*.45-3,y-3,x+j*s*.45+3,y+3),fill=c)
    if k=='plus':d.ellipse((x-s*.5,y-s*.5,x+s*.5,y+s*.5),outline=c,width=w);d.line((x-s*.25,y,x+s*.25,y),fill=c,width=w);d.line((x,y-s*.25,x,y+s*.25),fill=c,width=w)
    if k=='full':
        for a,b in((-1,-1),(1,-1),(1,1),(-1,1)):d.line([(x+a*s*.5,y+b*s*.15),(x+a*s*.5,y+b*s*.5),(x+a*s*.15,y+b*s*.5)],fill=c,width=w)
    if k=='qr':
        for a,b in((-1,-1),(1,-1),(-1,1)):d.rectangle((x+a*s*.32-s*.2,y+b*s*.32-s*.2,x+a*s*.32+s*.2,y+b*s*.32+s*.2),outline=c,width=w)
        d.rectangle((x+s*.15,y+s*.15,x+s*.5,y+s*.5),fill=c)
    if k=='info':d.ellipse((x-s*.52,y-s*.52,x+s*.52,y+s*.52),outline=c,width=w);d.line((x,y-s*.05,x,y+s*.27),fill=c,width=w);d.ellipse((x-3,y-s*.3,x+3,y-s*.3+6),fill=c)
    if k in('eye','noeye'):
        d.arc((x-s*.65,y-s*.4,x+s*.65,y+s*.8),200,340,fill=c,width=w);d.ellipse((x-s*.2,y-s*.15,x+s*.2,y+s*.25),fill=c)
        if k=='noeye':d.line((x-s*.55,y-s*.5,x+s*.55,y+s*.55),fill=c,width=w)
    if k=='flag':d.rounded_rectangle((x-s*.5,y-s*.5,x+s*.5,y+s*.35),8,outline=c,width=w);d.line((x,y-s*.3,x,y),fill=c,width=w);d.ellipse((x-3,y+s*.12,x+3,y+s*.12+6),fill=c)
    if k=='gear':d.ellipse((x-s*.45,y-s*.45,x+s*.45,y+s*.45),outline=c,width=w+2)
    if k=='slid':
        for j in(-1,0,1):d.line((x-s*.55,y+j*s*.35,x+s*.55,y+j*s*.35),fill=c,width=w);q=x+(-.2,.25,-.05)[j+1]*s;d.ellipse((q-6,y+j*s*.35-6,q+6,y+j*s*.35+6),fill=c)
    if k=='remix':d.arc((x-s*.5,y-s*.5,x+s*.5,y+s*.5),200,340,fill=c,width=w);d.arc((x-s*.5,y-s*.5,x+s*.5,y+s*.5),20,160,fill=c,width=w);d.line((x-s*.16,y,x+s*.16,y),fill=c,width=w);d.line((x,y-s*.16,x,y+s*.16),fill=c,width=w)
    if k=='seq':d.rounded_rectangle((x-s*.55,y-s*.45,x-s*.1,y+s*.45),5,outline=c,width=w);d.rounded_rectangle((x+s*.05,y-s*.45,x+s*.5,y+s*.45),5,outline=c,width=w)
def kb(w,dark):
    """русская клавиатура"""
    h=470;im=Image.new('RGB',(w,h),(27,29,33) if dark else (209,212,218));d=ImageDraw.Draw(im);k=(69,72,79) if dark else (255,255,255);c=(255,255,255) if dark else (10,10,12);y=18
    for r,t in enumerate(('йцукенгшщзхъ','фывапролджэ','ячсмитьбю')):
        kw=(w-16)/12 if r<2 else (w-16)/11.4;kw=(w-16)/len(t) if r<2 else kw;off=(w-kw*len(t))/2
        for j,ch in enumerate(t):x=off+j*kw;d.rounded_rectangle((x+4,y,x+kw-4,y+70),9,fill=k);tx(d,x+kw/2,y+47,ch,35,c,R_,'ms')
        if r==2:
            s=(50,53,59) if dark else (172,177,187);d.rounded_rectangle((12,y,off-12,y+70),9,fill=s);d.rounded_rectangle((w-off+12,y,w-12,y+70),9,fill=s)
            x=off/2;d.line([(x-13,y+38),(x,y+24),(x+13,y+38)],fill=c,width=4);x=w-off/2;d.line((x-12,y+35,x+12,y+35),fill=c,width=4)
        y+=86
    s=(50,53,59) if dark else (172,177,187);d.rounded_rectangle((12,y,122,y+70),9,fill=s);tx(d,67,y+45,'123',28,c,R_,'ms');d.rounded_rectangle((134,y,w-176,y+70),9,fill=k);d.rounded_rectangle((w-164,y,w-12,y+70),9,fill=(10,122,255))
    icon(d,'lupa',w-86,y+36,26,(255,255,255),5);return im
Q='личный бренд'
def g_img(L,cols,w,dark):
    cw=(w-4*(cols-1))//cols;ch=int(cw*1.33) if dark else int(cw*1.34);rows=len(L)//cols;rh=ch+(4 if dark else 118);im=Image.new('RGB',(w,rows*rh),(12,15,18) if dark else (255,255,255));d=ImageDraw.Draw(im)
    for i in range(rows*cols):
        t=Image.open(F_[L[i]]).convert('RGB');k=cw/t.width;t=t.resize((cw,int(t.height*k)),Image.LANCZOS);o=(t.height-ch)//2;t=t.crop((0,o,cw,o+ch));x,y=(i%cols)*(cw+4),(i//cols)*rh
        if dark:
            im.paste(t,(x,y));v=VW.get(L[i])
            if v:icon(d,'eye',x+22,y+ch-24,20,(255,255,255),3);tx(d,x+38,y+ch-14,v,24,(255,255,255),B_)
        else:
            m=Image.new('L',(cw-10,ch),0);ImageDraw.Draw(m).rounded_rectangle((0,0,cw-11,ch-1),12,fill=255);im.paste(t.crop((5,0,cw-5,ch)),(x+5,y),m);b=CAPT[i%len(CAPT)];tx(d,x+12,y+ch+34,b[0],25,(20,20,22));tx(d,x+12,y+ch+64,b[1],25,(20,20,22));im.paste(AVA.resize((34,34)),(x+12,y+ch+74),AVM.resize((34,34)));tx(d,x+54,y+ch+99,'sikalievv',21,(110,110,115))
    return im
VW={}
CAPT=[('Почему тебя не','покупают #продажи'),('Что любитель','делает не так'),('Привычки','топ-уровня #блог'),('Никогда не говори','так клиенту'),('Три победы','каждый день'),('Личный бренд','за 90 секунд'),('Скидка работает','только на своих'),('Одна проблема','в неделю')]
AVA=Image.open('ava.jpg').convert('RGB').resize((120,120),Image.LANCZOS);AVM=Image.new('L',(480,480),0);ImageDraw.Draw(AVM).ellipse((0,0,479,479),fill=255);AVM=AVM.resize((120,120),Image.LANCZOS)
_C={}
def once(k,f):
    if k not in _C:_C[k]=f()
    return _C[k]
class Reel:
    def __init__(s,f,a,n):
        c=cv2.VideoCapture(f);c.set(1,a);s.L=[]
        for _ in range(n):
            r,x=c.read();s.L.append(Image.fromarray(cv2.cvtColor(cv2.resize(x,(748,1330),interpolation=cv2.INTER_AREA)[:,52:696],cv2.COLOR_BGR2RGB)))
    def __getitem__(s,i):return s.L[max(0,min(len(s.L)-1,i))].copy()
DK=(12,15,18);W1=(244,246,248);G1=(142,148,156)
def head_ig(d,w,cur):
    d.rounded_rectangle((26 if cur else 108,14,w-142 if cur else w-26,72),16,fill=(38,41,47));icon(d,'lupa',52 if cur else 134,44,24,G1,4);tx(d,76 if cur else 158,54,Q,30,W1)
    if cur:x=76+font(R_,30).getlength(Q)+3;d.rectangle((x,26,x+2,60),fill=(90,150,255));tx(d,w-18,54,'Отмена',28,W1,R_,'rs')
    else:icon(d,'back',52,44,32,W1,5)
def ig(q):
    """Инстаграм: поиск → сетка → ролик → меню → папка. q — кадр от появления (тайминг референса)"""
    w,h=SCW,SCH
    def s1():
        im=Image.new('RGB',(w,h),DK);d=ImageDraw.Draw(im);head_ig(d,w,True);d.ellipse((40,126,76,162),outline=W1,width=3);d.line([(58,134),(58,146),(66,150)],fill=W1,width=3);tx(d,110,155,Q,28,W1)
        for k in range(9):y=216+k*88;d.ellipse((30,y,90,y+60),fill=(25,28,33));d.rounded_rectangle((110,y+10,350,y+24),7,fill=(25,28,33));d.rounded_rectangle((110,y+38,290,y+50),6,fill=(22,25,29))
        return im
    def s2():
        im=Image.new('RGB',(w,h),DK);d=ImageDraw.Draw(im);head_ig(d,w,False);x=30
        for j,t in enumerate(('Для вас','Аккаунты','Аудио','Теги','Места')):tx(d,x,124,t,25,W1 if j==0 else G1,B_ if j==0 else M_);l=font(M_,25).getlength(t);j==0 and d.rectangle((x-6,140,x+l+6,143),fill=W1);x+=l+34
        return im
    if q<19:
        im=once('s1',s1).copy();k=ease5((q-13)/8);im.paste(once('kbd',lambda:kb(w,True)),(0,int(h-470+470*k)))
        if q>=16:im.paste(once('s2',s2),(int(w*(1-ease5((q-15)/7))),0))
        return im
    if q<57:
        im=once('s2',s2).copy()
        if q>=34:
            g=once('igg',lambda:g_img(IGG,3,w,True));sc=int(640*ease5((q-37)/15)+140*smooth((q-48)/10));m=min(1,(q-33)/3);z=g.crop((0,sc,w,sc+h-144))
            v=640*(ease5((q-36)/15)-ease5((q-37)/15))
            if v>10:z=Image.fromarray(np.mean([np.array(g.crop((0,max(0,int(sc-v*j/4)),w,max(0,int(sc-v*j/4))+h-144)),np.float32) for j in range(4)],0).astype(np.uint8))
            im.paste(Image.blend(im.crop((0,144,w,h)),z,m),(0,144))
        return im
    r=once('ir',lambda:Reel('/home/claude/pub/src_tri_pobedy.mp4',IRA,90));im=r[q-57];d=ImageDraw.Draw(im,'RGBA')
    icon(d,'back',44,44,32,(255,255,255),5);X=w-44
    for k,y in(('heart',h-560),('comm',h-462),('send',h-368),('save',h-276),('dots',h-196)):icon(d,k,X,y,44,(255,255,255),5)
    im.paste(AVA.resize((60,60)),(26,h-176),AVM.resize((60,60)));tx(d,100,h-136,'sikalievv',28,(255,255,255),B_);d.rounded_rectangle((26,h-88,w-26,h-26),31,fill=(40,42,48,235));tx(d,54,h-47,'Добавьте комментарий…',25,(165,168,175))
    up=ease5((q-59)/7)*(1-ease5((q-86)/6));sv=ease5((q-99)/9);dim=max(up,sv)
    if dim>0:im=Image.blend(im,once('bk',lambda:Image.new('RGB',(w,h),(6,8,10))),.62*dim)
    if up>0:
        def menu():
            H=950;m=Image.new('RGB',(w,H),(21,25,29));d=ImageDraw.Draw(m);d.rounded_rectangle((w/2-26,18,w/2+26,22),2,fill=(120,125,132));c=(34,39,45)
            for j,(k,t) in enumerate((('save','Сохранить'),('remix','Ремикс'),('seq','Серия'))):x=24+j*202;d.rounded_rectangle((x,58,x+190,172),16,fill=c);icon(d,k,x+95,100,36,W1,4);tx(d,x+95,154,t,21,W1,R_,'ms')
            y=190
            for L in((('full','На весь экран'),),(('qr','QR-код'),),(('info','Почему вы это видите'),('eye','Интересно'),('noeye','Не интересно'),('flag','Пожаловаться')),(('gear','Настройки рекомендаций'),('slid','Ваш алгоритм'))):
                d.rounded_rectangle((24,y,w-24,y+len(L)*80),16,fill=c)
                for j,(k,t) in enumerate(L):cc=(236,72,86) if k=='flag' else W1;icon(d,k,70,y+40+j*80,38,cc,4);tx(d,118,y+50+j*80,t,28,cc);j and d.line((24,y+j*80,w-24,y+j*80),fill=(24,28,33),width=2)
                y+=len(L)*80+14
            return m
        m=once('menu',menu);im.paste(m,(0,int(h-950*up)))
        if 79<=q<86:ImageDraw.Draw(im,'RGBA').rounded_rectangle((24,int(h-950*up)+58,214,int(h-950*up)+172),16,fill=(255,255,255,60))
    if sv>0:
        def fold():
            H=580;m=Image.new('RGB',(w,H),(21,25,29));d=ImageDraw.Draw(m);d.rounded_rectangle((w/2-26,18,w/2+26,22),2,fill=(120,125,132))
            def row(y,i,a,b,s,ic):
                t=Image.open(F_[i]).convert('RGB').resize((84,149)).crop((0,24,84,108));k=Image.new('L',(84,84),0);ImageDraw.Draw(k).rounded_rectangle((0,0,83,83),10,fill=255);m.paste(t,(24,y),k);tx(d,128,y+36,a,28,W1,B_);tx(d,128,y+68,b,23,G1);icon(d,ic,w-46,y+42,38,W1,0 if ic=='save' else 4)
            row(50,109,'Сохранено','Закрытая',1,'save');d.rectangle((0,150,w,152),fill=(33,38,44));tx(d,24,206,'Подборки',28,W1,B_);tx(d,w-24,206,'Новая подборка',25,(90,130,255),R_,'rs');row(236,76,'Хуки','Закрытая',0,'plus');row(346,24,'Форматы','Закрытая',0,'plus');row(456,88,'Монтаж','Закрытая',0,'plus');return m
        im.paste(once('fold',fold),(0,int(h-580*sv)))
    return im
def tt(q):
    """ТикТок: подсказки → выдача → ролик → сохранено"""
    w,h=SCW,SCH;BKc=(18,18,20)
    def hd(d,x1):
        icon(d,'back',34,44,30,BKc,5);d.rounded_rectangle((72,14,x1,74),12,fill=(241,241,243));icon(d,'lupa',100,44,24,(80,80,84),4);tx(d,126,54,Q,29,BKc)
    def s1():
        im=Image.new('RGB',(w,h),(255,255,255));d=ImageDraw.Draw(im);hd(d,w-120);tx(d,w-18,54,'Найти',28,(254,44,85),B_,'rs')
        for k,t in enumerate(('','с нуля','эксперта','в соцсетях','примеры','2027','психология','ошибки','обучение')):
            y=130+k*78;icon(d,'lupa',46,y,24,(130,130,134),3);tx(d,84,y+10,Q,28,(130,130,134));tx(d,84+font(R_,28).getlength(Q+' '),y+10,t,28,BKc,B_);d.line([(w-54,y+10),(w-36,y-8)],fill=(150,150,154),width=3)
        im.paste(kb(w,False),(0,h-470));return im
    def s2():
        im=Image.new('RGB',(w,h),(255,255,255));d=ImageDraw.Draw(im);hd(d,w-70);icon(d,'dots',w-34,44,26,BKc);x=34
        for j,t in enumerate(('Топ','Видео','Люди','Фото','Хештеги','Звуки')):tx(d,x,126,t,26,BKc if j==0 else (125,125,130),B_ if j==0 else M_);l=font(M_,26).getlength(t);j==0 and d.rectangle((x-4,140,x+l+4,144),fill=BKc);x+=l+34
        return im
    if q<12:return once('t1',s1).copy()
    if q<33:
        im=once('t2',s2).copy();g=once('ttg',lambda:g_img(TTG,2,w,False));sc=int(470*ease5((q-13)/17));v=470*(ease5((q-12)/17)-ease5((q-13)/17));n=4 if v>10 else 1
        im.paste(Image.fromarray(np.mean([np.array(g.crop((0,max(0,int(sc-v*j/4)),w,max(0,int(sc-v*j/4))+h-156)),np.float32) for j in range(n)],0).astype(np.uint8)),(0,156));return im
    r=once('tr',lambda:Reel('/home/claude/pub/src_ne_govori_klientu.mp4',TRA,110));im=r[q-33];d=ImageDraw.Draw(im,'RGBA');ok=q>=72;X=w-46
    icon(d,'back',34,44,30,(255,255,255),5);d.rounded_rectangle((70,14,w-20,74),12,outline=(255,255,255,150),width=2);icon(d,'lupa',100,44,24,(255,255,255),4);tx(d,126,54,'Найти похожее',27,(225,225,228));tx(d,w-38,54,'Найти',27,(255,255,255),B_,'rs')
    im.paste(AVA.resize((76,76)),(X-38,h-720),AVM.resize((76,76)))
    icon(d,'heart',X,h-582,58,(255,255,255),0);icon(d,'comm',X,h-484,48,(255,255,255),6);k=1+.45*math.sin(math.pi*min(1,max(0,(q-71)/8)));icon(d,'save',X,h-386,50*k,(255,205,40) if ok else (255,255,255),0);icon(d,'send',X,h-292,50,(255,255,255),6)
    tx(d,24,h-214,'sikalievv',30,(255,255,255),B_);tx(d,24,h-172,'Никогда не говори так клиенту',26,(235,235,238));d.rounded_rectangle((20,h-86,w-20,h-24),31,fill=(44,44,48,235));tx(d,48,h-46,'Добавить комментарий…',25,(165,165,170))
    if ok:
        o=min(1,(q-71)/4);y=h-190+int((1-ease5((q-71)/8))*60);d.rounded_rectangle((20,y,w-20,y+74),14,fill=(64,64,68,int(250*o)));d.ellipse((42,y+21,74,y+53),fill=(255,255,255));d.line([(50,y+37),(56,y+44),(67,y+31)],fill=(40,40,44),width=4);tx(d,90,y+47,'Сохранено',28,(255,255,255),B_);tx(d,w-42,y+47,'Подборки',26,(90,160,255),M_,'rs')
    return im
IRA,TRA=400,70
if __name__=='__main__':
    L=[ig(q) for q in(6,17,28,44,55,58,62,75,90,110)]+[tt(q) for q in(4,15,28,40,80)]
    B=Image.new('RGB',(8*330,2*690),(128,128,128))
    for i,x in enumerate(L):B.paste(x.resize((322,665),Image.LANCZOS),((i%8)*330+4,(i//8)*690+8))
    B.save('/tmp/cmp/ui.jpg',quality=92)
