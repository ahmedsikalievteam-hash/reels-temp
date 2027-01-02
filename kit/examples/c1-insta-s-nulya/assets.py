from eng import *
import math,random
BK=(17,17,19);GR=(142,142,147)
# --- сетка его роликов
def grid():
    N=['blog_vozmozhnosti','kontrast','ne_govori_klientu','silnyy_lichnyy_brend_90_sekund','privychki','priznaki_nizkogo_intellekta','nedoskazannost','tri_pobedy','nezrelost','rilsy','kupyat_seychas','silnyi_v_marketinge','pravda_matka','struktura_video','vysokaya_planka']
    cw,ch=176,313;g=5;im=Image.new('RGBA',(cw*5+g*4,ch*3+g*2),(255,255,255,0))
    for i,n in enumerate(N):
        t=Image.open(f'th/{n}.png').convert('RGB').resize((cw,ch),Image.LANCZOS);im.paste(t,((i%5)*(cw+g),(i//5)*(ch+g)))
    m=rr(im.width,im.height,22,(255,255,255,255));im.putalpha(Image.fromarray(np.minimum(np.array(im)[...,3],np.array(m)[...,3])));return im
# --- профиль
ava=Image.open('ava.jpg').convert('RGB').resize((456,456),Image.LANCZOS)
def profile(nick='sikalievv',name='Ахмед | маркетинг, ИИ, продажи',foll='7 824',fc=1.,cur=None):
    S=2;im=Image.new('RGBA',(960*S,420*S),(0,0,0,0));d=ImageDraw.Draw(im)
    d.line([(46*S,34*S),(24*S,56*S),(46*S,78*S)],fill=BK,width=5*S,joint='curve')
    x=pt(d,(92*S,72*S),nick,46*S,BK)
    if cur=='nick':d.rounded_rectangle((x+4*S,32*S,x+8*S,80*S),2*S,fill=(64,120,255))
    # колокольчик и точки
    bx,by=800*S,54*S;d.arc((bx-19*S,by-24*S,bx+19*S,by+14*S),180,360,fill=BK,width=4*S);d.line([(bx-18*S,by-5*S),(bx-18*S,by+8*S),(bx-25*S,by+17*S),(bx+25*S,by+17*S),(bx+18*S,by+8*S),(bx+18*S,by-5*S)],fill=BK,width=4*S,joint='curve');d.arc((bx-8*S,by+14*S,bx+8*S,by+28*S),10,170,fill=BK,width=4*S)
    for k in range(3):d.ellipse(((878+k*17)*S,51*S,(886+k*17)*S,59*S),fill=BK)
    # аватар с кольцом
    cx,cy,R=122*S,246*S,104*S;ring=Image.new('RGBA',(2*R,2*R),(0,0,0,0));yy,xx=np.mgrid[0:2*R,0:2*R];t=((xx+(2*R-yy))/(4*R))[...,None];c=(1-t)*np.array([250,170,70])+t*np.array([200,50,170]);rg=np.dstack([c,np.full((2*R,2*R),255)]).astype(np.uint8);m=Image.new('L',(2*R,2*R),0);md=ImageDraw.Draw(m);md.ellipse((0,0,2*R-1,2*R-1),fill=255);md.ellipse((6*S,6*S,2*R-6*S,2*R-6*S),fill=0);im.paste(Image.fromarray(rg,'RGBA'),(cx-R,cy-R),m)
    r=R-12*S;a=ava.resize((2*r,2*r),Image.LANCZOS);m=Image.new('L',(2*r,2*r),0);ImageDraw.Draw(m).ellipse((0,0,2*r-1,2*r-1),fill=255);im.paste(a,(cx-r,cy-r),m)
    x=pt(d,(262*S,206*S),name,37*S,BK)
    if cur=='name':d.rounded_rectangle((x+4*S,172*S,x+8*S,214*S),2*S,fill=(64,120,255))
    for X,a_,b_,al in((262,'158','публикаций',1),(486,foll,'подписчиков',fc),(742,'14','подписок',1)):
        col=tuple(int(255-(255-v)*al) for v in BK);pt(d,(X*S,284*S),a_,42*S,col);pt(d,(X*S,328*S),('подписчика' if b_=='подписчиков' and a_[-1] in '234' else b_),31*S,(60,60,64))
    return im.resize((960,420),Image.LANCZOS)
# --- строка описания с эмодзи
def line(emo,t):
    S=2;im=Image.new('RGBA',(960*S,74*S),(0,0,0,0));e=Image.new('RGBA',(150,150),(0,0,0,0));ImageDraw.Draw(e).text((6,6),emo,font=ImageFont.truetype('/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf',109),embedded_color=True);b=e.getbbox();e=e.crop(b);k=50*S/max(e.size);e=e.resize((int(e.width*k),int(e.height*k)),Image.LANCZOS);im.alpha_composite(e,(10*S,12*S));d=ImageDraw.Draw(im);pt(d,(84*S,53*S),t,39*S,BK);return im.resize((960,74),Image.LANCZOS)
# --- обложки чужих роликов: рисованные, без людей
PAL=[((20,24,38),(70,96,180)),((40,12,16),(200,54,44)),((12,34,30),(40,150,110)),((38,26,8),(226,160,50)),((28,14,44),(150,80,220)),((18,18,20),(96,96,104)),((10,30,48),(40,140,210)),((46,14,34),(220,70,130))]
HK=['3 ошибки\nв блоге','Никогда\nтак не\nделай','Как я\nначал\nс нуля','Вот\nпочему\nне видят','5 фраз\nдля\nпродаж','Сделай\nэто\nсегодня','Честно\nпро\nденьги','Хватит\nбояться\nкамеры','Один\nприём,\nи всё','Твой\nпрофиль\nпустой','Снимай\nвот так','Не говори\nэто']
VW=['1,4 млн','2,1 млн','1,2 млн','3,8 млн','1,1 млн','5,2 млн','1,9 млн','2,6 млн','1,3 млн','4,4 млн','1,7 млн','2,9 млн']
def cover(i,w,h,big=False):
    a,b=PAL[i%len(PAL)];yy,xx=np.mgrid[0:h,0:w];t=np.clip(1-np.hypot((xx-w*(.25+.5*((i*37)%10)/10))/w,(yy-h*(.2+.5*((i*53)%10)/10))/h)*1.25,0,1)[...,None]**1.5;c=np.array(a)*(1-t)+np.array(b)*t;c*=1-.45*(yy/h)[...,None]**2;rs=np.random.RandomState(i);c+=rs.normal(0,3,(h,w,1));im=Image.fromarray(np.clip(c,0,255).astype(np.uint8)).convert('RGBA');d=ImageDraw.Draw(im);z=int(w*(.142 if big else .19));L=HK[i%len(HK)].split('\n');y=h*.5-len(L)*z*.55
    for l in L:pt(d,(w/2,y+z*.8),l,z,(255,255,255),anchor='ms');y+=z*1.08
    if not big:
        q=int(w*.1);d.polygon([(w*.07,h-q*1.9),(w*.07,h-q*.9),(w*.07+q*.85,h-q*1.4)],fill='white');pt(d,(w*.07+q*1.25,h-q*.95),VW[i%len(VW)],int(w*.125),(255,255,255))
    return im
def searchbar(d,S,w,dark,q,cur):
    d.rounded_rectangle((16*S,56*S,(w-16)*S,104*S),14*S,fill=(38,38,42) if dark else (238,238,241));c=(150,150,156);d.ellipse((30*S,70*S,46*S,86*S),outline=c,width=3*S);d.line((44*S,85*S,51*S,92*S),fill=c,width=3*S)
    x=pt(d,(62*S,90*S),q,26*S,(245,245,245) if dark else BK)
    if cur:d.rectangle((x+3*S,68*S,x+5*S,94*S),fill=(64,120,255))
def keyboard(im,S,w,h,dark):
    d=ImageDraw.Draw(im);y0=h-236;d.rectangle((0,y0*S,w*S,h*S),fill=(28,28,31) if dark else (210,212,218));k=(74,74,79) if dark else (255,255,255);rows=['йцукенгшщзх','фывапролджэ','ячсмитьбю']
    for r,t in enumerate(rows):
        n=len(t);kw=(w-14)/11;off=(w-n*kw)/2
        for j,c in enumerate(t):
            x=off+j*kw;y=y0+12+r*50;d.rounded_rectangle(((x+2.5)*S,y*S,(x+kw-2.5)*S,(y+41)*S),5*S,fill=k);pt(d,((x+kw/2)*S,(y+29)*S),c,21*S,(255,255,255) if dark else BK,anchor='ms',tr=0)
    d.rounded_rectangle((100*S,(y0+162)*S,(w-100)*S,(y0+203)*S),5*S,fill=k);d.rounded_rectangle(((w-92)*S,(y0+162)*S,(w-8)*S,(y0+203)*S),5*S,fill=(40,110,255));pt(d,((w-50)*S,(y0+189)*S),'Найти',17*S,(255,255,255),anchor='ms',tr=0)
_G={}
def gridimg(seed,w,cols=3):
    if (seed,w) not in _G:
        cw=(w-4*(cols-1))//cols;ch=int(cw*1.62);im=Image.new('RGBA',(w,ch*5+16),(0,0,0,255))
        for i in range(cols*5):im.paste(cover(seed+i*(1 if seed<5 else 5),cw,ch),((i%cols)*(cw+4),(i//cols)*(ch+4)))
        _G[seed,w]=im
    return _G[seed,w]
Q='личный бренд'
def phone(kind,p,w=400,h=800):
    """kind: ig тёмный, tt светлый; p — фазы: (печать 0..1, сетка: прокрутка px или None, ролик 0..1, сохранено 0..1)"""
    S=2;dark=kind=='ig';ty,sc,op,sv=p;im=Image.new('RGBA',(w*S,h*S),(12,12,14,255) if dark else (255,255,255,255));d=ImageDraw.Draw(im);fg=(245,245,245) if dark else BK
    pt(d,(34*S,36*S),'2:14',21*S,fg,tr=0);d.rounded_rectangle(((w/2-58)*S,14*S,(w/2+58)*S,42*S),14*S,fill=(0,0,0))
    searchbar(d,S,w,dark,Q[:round(ty*len(Q))],ty<1)
    if sc is None:keyboard(im,S,w,h,dark)
    else:
        tabs=['Для вас','Аккаунты','Рилс'] if dark else ['Топ','Видео','Люди'];x=26
        for j,t in enumerate(tabs):pt(d,(x*S,146*S),t,24*S,fg if j==(0 if dark else 1) else GR);x+=30+sum(font(SANS,24).getlength(c) for c in t)
        g=gridimg(0 if dark else 7,w*S,3 if dark else 2);im.paste(g.crop((0,int(sc*S),w*S,int(sc*S)+(h-164)*S)),(0,164*S))
    if op>0:
        r=cover(3 if dark else 8,w*S,h*S,True);rd=ImageDraw.Draw(r);n='3,8 млн' if dark else '1,3 млн'
        rd.polygon([(26*S,(h-112)*S),(26*S,(h-84)*S),(50*S,(h-98)*S)],fill='white');pt(rd,(62*S,(h-86)*S),n+' просмотров',31*S,(255,255,255));rd.rounded_rectangle((26*S,(h-62)*S,230*S,(h-50)*S),6*S,fill=(255,255,255,90));rd.rounded_rectangle((26*S,(h-40)*S,160*S,(h-28)*S),6*S,fill=(255,255,255,60))
        X=(w-46)*S
        hx,hy=X,(h-330)*S;rd.ellipse((hx-17*S,hy-13*S,hx+1*S,hy+5*S),fill='white');rd.ellipse((hx-1*S,hy-13*S,hx+17*S,hy+5*S),fill='white');rd.polygon([(hx-16*S,hy+1*S),(hx+16*S,hy+1*S),(hx,hy+19*S)],fill='white')
        cy=(h-258)*S;rd.ellipse((X-16*S,cy-15*S,X+16*S,cy+15*S),outline='white',width=4*S);rd.polygon([(X+6*S,cy+10*S),(X+18*S,cy+20*S),(X+15*S,cy+2*S)],fill='white')
        by=(h-186)*S;k=1+.5*math.sin(math.pi*min(1,sv)) if 0<sv<1 else 1;bw,bh=13*S*k,18*S*k;P=[(X-bw,by-bh),(X+bw,by-bh),(X+bw,by+bh),(X,by+bh*.35),(X-bw,by+bh)]
        if sv>.3:rd.polygon(P,fill=(255,205,60))
        else:rd.line(P+[P[0]],fill='white',width=4*S,joint='curve')
        if sv>.3:
            o=min(1,(sv-.3)*3);tw=188;rd.rounded_rectangle(((w/2-tw/2)*S,70*S,(w/2+tw/2)*S,118*S),24*S,fill=(255,255,255,int(240*o)));pt(rd,(w/2*S,102*S),'Сохранено',26*S,(17,17,19),anchor='ms')
        if op<1:
            e=ease(op);rw,rh=int(w*S*(.34+.66*e)),int(h*S*(.34+.66*e));r=r.resize((rw,rh));cx,cy=int(w*S*(.5*e+.17*(1-e))),int(h*S*(.5*e+.38*(1-e)));im.paste(r,(cx-rw//2,cy-rh//2),r)
        else:im=r
    im=im.resize((w,h),Image.LANCZOS);m=rr(w,h,52,(255,255,255,255));im.putalpha(m.split()[3]);fr=rr(w+14,h+14,58,(24,24,27,255) if dark else (70,70,76,255));fr.alpha_composite(im,(7,7));return fr
# --- список сценариев
T30=['Как понять, что ты эмоционально незрелый','Признаки низкого интеллекта','Контраст продаёт','Никогда не говори клиенту…','Не будь эгоистом в контенте','Почему время летит быстрее','Даже профи промахиваются','Какой контент постить под какую цель','Высокая планка и плевать на качество','Скидка работает только на своих','Психология контента','7 фраз, которые нельзя говорить','Три победы','Рилсы или сторис','Как сделать так, чтобы купили сейчас','Говори как на видеозвонке','Привычки топ-уровня','4 вопроса, которые я задаю','4 месяца вместо 4 лет','Рублю правду-матку','Тебе не нужна мотивация','Блог нужен, чтобы тебя нашли','Сильный личный бренд за 90 секунд','Стань сильным в маркетинге','Структура видео','Недосказанность','5 видео про контент','Империя одного человека','Как слезть с телефона','Инстаграм с нуля']
def scripts():
    rh=118;im=Image.new('RGBA',(1100,rh*30+40),(0,0,0,0));d=ImageDraw.Draw(im)
    for i,t in enumerate(T30):
        y=i*rh+20;c=(235,64,52) if i%3 else (90,200,120);d.ellipse((18,y+22,42,y+46),fill=c);pt(d,(70,y+50),t,45,(238,238,240));d.rounded_rectangle((70,y+72,70+150+(i*67)%170,y+84),6,fill=(255,255,255,70))
    return im
# --- карточки подписок (настоящие, имена закрыты)
def subs():
    o=[]
    for n,im in pickle.load(open('subs.pkl','rb')):
        r=Image.fromarray(im[...,::-1]).convert('RGBA');w=640;k=(w-24)/r.width;r=r.resize((w-24,int(r.height*k)),Image.LANCZOS);h=r.height+14;c=rr(w,h,34,(254,254,254,255));m=Image.new('L',r.size,255);c.paste(r,(14,7));mm=rr(w,h,34,(255,255,255,255));c.putalpha(mm.split()[3]);o.append(spr(shadowed(c,24,14,.38)))
    return o
if __name__=='__main__':
    B=Image.new('RGB',(2100,1900),(255,255,255))
    g=grid();B.paste(g,(20,20),g);p=profile();B.paste(p,(960,20),p)
    for i,(e_,t_) in enumerate((('🚀','Помогаю экспертам продавать через блог'),('👀','2 млн $ продаж через блоги клиентов'),('👇','Напиши «БЛОГ» в директ'))):l=line(e_,t_);B.paste(l,(960,460+i*80),l)
    for i,(k,ph) in enumerate((('ig',(.6,None,0,0)),('ig',(1,60,0,0)),('ig',(1,60,1,1)),('tt',(1,80,0,0)),('tt',(1,80,1,0)))):q=phone(k,ph);B.paste(q,(20+i*415,1040),q)
    s=scripts().crop((0,0,1000,330));bg=Image.new('RGB',s.size,(20,8,8));bg.paste(s,(0,0),s);B.paste(bg,(1010,710))
    B.save('as.png')
