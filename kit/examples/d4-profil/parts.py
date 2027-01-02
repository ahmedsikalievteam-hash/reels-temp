# сетка рилсов, чат, деньги, карточки — все в 1080 px по ширине
import numpy as np,cv2
from PIL import Image,ImageDraw,ImageFont,ImageFilter
from ui import *
M='/home/claude/reels-temp/kit/fonts/Montserrat-%d.ttf';G='g/';PF=B
def sharp(im):return im.filter(ImageFilter.UnsharpMask(1.2,60,2))
IDS=['01a2d24e-aac1-7281-b679-df00f75864f8','01a2bd82-c553-732a-a70e-30774a4181e4','01a2a8b2-e382-70ba-9b45-2488d010a493','01a2bd82-c0d6-73f5-b40a-1273c47968f8','01a29e51-3085-70e5-b2ba-7adb2bbeda3b','01a29e51-2e51-7129-a21c-2985d1fda5a6']
CY=[.41,.324,.45,.40,.33,.37]
def cells(y0=126,w=268,h=282,g=10):
    x0=(1080-3*w-2*g)//2;return [(x0+(w+g)*(i%3),y0+(h+g)*(i//3),w,h) for i in range(6)]
def grid():
    im=Image.new('RGB',(1080,1050),(0,0,0));d=ImageDraw.Draw(im);MK=[]
    for i,(x,y,w,h) in enumerate(cells()):
        p=Image.open(G+IDS[i]+'.jpg').convert('RGB');s=p.width;hh=int(s*h/w);c=int(np.clip(p.height*CY[i]-hh/2,0,p.height-hh));l=int(s*.17) if i==2 else 8;e=(s-8-l)/(s-16);hh=int(hh*e);c+=int(hh*(1-e)/2);p=sharp(p.crop((l,c+8,s-8,c+hh-8)).resize((w,h),Image.LANCZOS));im.paste(p,(x,y));MK.append((x,y,w,h))
        X,Y=x+w-40,y+14
        if i<3:   # булавка
            t=Image.new('RGBA',(120,120),(0,0,0,0));e=ImageDraw.Draw(t);e.rounded_rectangle((40,8,80,20),5,fill='white');e.polygon([(47,20),(73,20),(77,50),(43,50)],fill='white');e.rounded_rectangle((30,50,90,62),6,fill='white');e.polygon([(56,62),(64,62),(60,108)],fill='white');t=t.rotate(-38,resample=Image.BICUBIC).resize((34,34),Image.LANCZOS);im.paste(t,(X-2,Y-4),t)
        else:
            t=Image.new('RGBA',(104,104),(0,0,0,0));e=ImageDraw.Draw(t);e.rounded_rectangle((6,6,98,98),24,fill='white');e.polygon([(40,30),(40,74),(76,52)],fill=(20,20,20));t=t.resize((26,26),Image.LANCZOS);im.paste(t,(X+2,Y),t)
    return im,MK
def etext(im,x,y,t,f,fill,em=None):
    d=ImageDraw.Draw(im);k=ImageFont.truetype('/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf',109);s=int(f.size*1.02)
    for ch in t:
        if ord(ch)==0xfe0f:continue
        if ord(ch)>0x2600 and ch not in '₽':
            e=Image.new('RGBA',(136,136),(0,0,0,0));ImageDraw.Draw(e).text((0,0),ch,font=k,embedded_color=True);e=e.resize((s,s),Image.LANCZOS);im.paste(e,(int(x),int(y-s*.84)),e);x+=s*1.04
        else:d.text((x,y),ch,font=f,fill=fill,anchor='ls');x+=f.getlength(ch)-.3
    return x
def inter(s,w):
    import ui;q0=ui.Q;ui.Q=1;f=ui.ft(s,w);ui.Q=q0;return f
def doodle(H_):
    rng=np.random.default_rng(4);im=Image.new('RGB',(1080,H_),(9,8,14));d=ImageDraw.Draw(im);c=(38,31,52)
    for y in range(20,H_,118):
        for x in range(-20,1100,124):
            X=x+rng.integers(-16,16)+(60 if (y//118)%2 else 0);Y=y+rng.integers(-14,14);k=rng.integers(0,7);r=22
            if k==0:d.ellipse((X-r,Y-r,X+r,Y+r),outline=c,width=3);d.line((X,Y-12,X,Y,X+9,Y+6),fill=c,width=3)
            elif k==1:d.rounded_rectangle((X-r,Y-15,X+r,Y+15),6,outline=c,width=3);d.line((X-r,Y-12,X,Y+4,X+r,Y-12),fill=c,width=3)
            elif k==2:d.rounded_rectangle((X-14,Y-24,X+14,Y+24),6,outline=c,width=3);d.line((X-5,Y+17,X+5,Y+17),fill=c,width=3)
            elif k==3:d.polygon([(X-24,Y),(X+24,Y-18),(X+6,Y+22),(X-3,Y+6)],outline=c,width=3)
            elif k==4:
                p=[(X+(24 if i%2==0 else 10)*np.sin(i*np.pi/5),Y-(24 if i%2==0 else 10)*np.cos(i*np.pi/5)) for i in range(10)];d.polygon(p,outline=c,width=3)
            elif k==5:d.arc((X-20,Y-20,X+20,Y+20),200,340,fill=c,width=3);d.rounded_rectangle((X-22,Y-4,X+22,Y+20),5,outline=c,width=3)
            else:d.line((X-20,Y+14,X-6,Y-4,X+4,Y+6,X+20,Y-16),fill=c,width=3)
    return im
BX,BW=118,790
def bubble(im,y,h,tail=True):
    d=ImageDraw.Draw(im);d.rounded_rectangle((BX,y,BX+BW,y+h),30,fill=(44,38,58))
def share(im,y):
    d=ImageDraw.Draw(im);X=BX+BW+46;d.ellipse((X-30,y-30,X+30,y+30),fill=(36,31,46));d.line((X-13,y+10,X-7,y-3,X+6,y-5),fill='white',width=5);d.polygon([(X+3,y-16),(X+17,y-4),(X+3,y+8)],fill='white')
def round_paste(im,p,x,y,r,corners=(1,1,1,1)):
    m=Image.new('L',(p.width*2,p.height*2),0);ImageDraw.Draw(m).rounded_rectangle((0,0,p.width*2-1,p.height*2-1),r*2,fill=255,corners=tuple(map(bool,corners)));im.paste(p,(x,y),m.resize(p.size,Image.LANCZOS))
def chat():
    im=doodle(4300);d=ImageDraw.Draw(im);A=[];y=70;t1,t2=inter(39,430),inter(39,650);ts=inter(25,400);GY=(150,144,166)
    def text(y,L,bold=()):
        for i,t in enumerate(L):
            if t:etext(im,BX+30,y+i*52-(0 if t else 0),t,t2 if i in bold else t1,(250,250,252))
        return y+(len(L)-1)*52
    # 1 фото + приветствие
    p=Image.open(PF+'x') if 0 else Image.open(PF+FOTO1[0]).convert('RGB').crop(FOTO1[1]);p=sharp(p.resize((BW,int(BW*p.height/p.width)),Image.LANCZOS));L=["Приветствую 👋 Это Ахмед!","","Ты написал слово «БЛОГ».","Держи тест: десять вопросов,","займёт одну минуту 👇"]
    h=p.height+40+52*len(L)+30;bubble(im,y,h);round_paste(im,p,BX,y,30,(1,1,0,0));A.append(y);yy=text(y+p.height+68,L);A.append(y+p.height-210);d.text((BX+BW-28,y+h-20),"16:19",font=ts,fill=GY,anchor='rs');share(im,y+h-46);y+=h+10
    d.rounded_rectangle((BX,y,BX+BW,y+92),24,fill=(62,54,84));d.text((BX+BW/2,y+46),"Пройти тест",font=inter(38,600),fill='white',anchor='mm');y+=92+34
    # 2 тест
    q_=Image.open('rf/q1.png').convert('RGB');q_=q_.crop((0,200,1170,1420));q_=q_.resize((BW,int(BW*q_.height/q_.width)),Image.LANCZOS);L=["Готово ✅ Вот что нашли:","блог собран на 80%,","не хватает пути до покупки."]
    h=q_.height+40+52*len(L)+30;bubble(im,y,h);round_paste(im,q_,BX,y,30,(1,1,0,0));A.append(y-26);text(y+q_.height+68,L,(1,));A.append(y+h-650);d.text((BX+BW-28,y+h-20),"16:21",font=ts,fill=GY,anchor='rs');share(im,y+h-46);y+=h+34
    # 3 кружок
    D=600;p=Image.open(PF+FOTO2[0]).convert('RGB').crop(FOTO2[1]).resize((D,D),Image.LANCZOS);m=Image.new('L',(D*2,D*2),0);ImageDraw.Draw(m).ellipse((0,0,2*D-1,2*D-1),fill=255);im.paste(p,(BX,y),m.resize((D,D),Image.LANCZOS));A.append(y-50);d.ellipse((BX+D/2-54,y+D/2-54,BX+D/2+54,y+D/2+54),fill=(20,18,26));d.polygon([(BX+D/2-17,y+D/2-28),(BX+D/2-17,y+D/2+28),(BX+D/2+30,y+D/2)],fill='white')
    d.text((BX+40,y+D+4),"0:20",font=ts,fill='white',anchor='ls');d.text((BX+D-30,y+D+4),"16:22",font=ts,fill='white',anchor='ls');share(im,y+D-90);y+=D+40
    L=["Оплата прошла ✅","","Доступ к урокам открыт.","Начни с первого 👇"];h=52*len(L)+56;bubble(im,y,h);text(y+62,L,(0,));d.text((BX+BW-28,y+h-20),"16:40",font=ts,fill=GY,anchor='rs');share(im,y+h-46);y+=h+10
    d.rounded_rectangle((BX,y,BX+BW,y+92),24,fill=(62,54,84));d.text((BX+BW/2,y+46),"Открыть урок 1",font=inter(38,600),fill='white',anchor='mm');A.append(y+92-700);return im,A
FOTO1=('2026-11-29-moskva-terrasa-gostinica-ukraina.jpg',(150,330,930,1060));FOTO2=('2026-11-29-podkast-studiya-chb.jpg',(20,500,620,1100))
def money(v,line):
    im=Image.new('RGB',(1080,1050),(0,0,0));d=ImageDraw.Draw(im);a=Image.new('RGB',(600,600));circle(a,AV,100,100,57,(70,40,730,700));
    f=ImageFont.truetype(M%800,118);t=f"{v:,}".replace(',',' ')+' ₽';w=sum(f.getlength(c)-5 for c in t);x=540-w/2;m=Image.new('L',im.size,0);e=ImageDraw.Draw(m)
    for c in t:e.text((x,430),c,font=f,fill=255,anchor='ls');x+=f.getlength(c)-5
    yy=np.clip((np.arange(1050)-340)/95,0,1)[:,None,None];g=Image.fromarray(np.broadcast_to(np.array((120,214,255))*(1-yy)+np.array((20,126,246))*yy,(1050,1080,3)).astype(np.uint8));gl=np.asarray(m.filter(ImageFilter.GaussianBlur(26)),np.float32)[...,None]/255;b=gl*np.array((10,92,210))*.75;im=Image.fromarray(b.astype(np.uint8));im.paste(g,(0,0),m)
    if line:
        p=Image.new('RGB',(900,360));import ui;circle(p,AV,75,60,52,(70,40,730,700));e=ImageDraw.Draw(p);e.ellipse((19*3-60*0,5*3,131*3,117*3-3),outline=(120,122,132),width=5)
        p=p.crop((60,0,900,360)).resize((350,150),Image.LANCZOS);W2=150+inter(42,450).getlength("7 563 подписчика");x=int(540-W2/2-18);im.paste(p,(x,490));d=ImageDraw.Draw(im);d.text((x+160,545),"sikalievv",font=inter(44,700),fill='white',anchor='ls');d.text((x+160,604),"7 563 подписчика",font=inter(42,420),fill=(214,216,224),anchor='ls')
    return im
def card():
    """две карточки за головой: слева Ахмед, справа тест"""
    W_,H_=405,300;L=Image.open(AV).convert('RGB');L=L.crop((10,130,790,130+int(780*H_/W_))).resize((W_,H_),Image.LANCZOS)
    R=Image.new('RGB',(W_*2,H_*2),(214,26,34));d=ImageDraw.Draw(R)
    for i in range(H_*2):d.line((0,i,W_*2,i),fill=(int(226-70*i/H_/2),int(30-16*i/H_/2),int(38-16*i/H_/2)))
    d.text((42,138),"ТЕСТ",font=ImageFont.truetype(M%800,142),fill='white',anchor='ls');d.text((46,222),"насколько готов",font=ImageFont.truetype(M%700,64),fill='white',anchor='ls');d.text((46,294),"твой блог",font=ImageFont.truetype(M%700,64),fill='white',anchor='ls')
    R=R.resize((W_,H_),Image.LANCZOS);o=Image.new('RGB',(W_*2,H_));o.paste(L,(0,0));o.paste(R,(W_,0));return o
