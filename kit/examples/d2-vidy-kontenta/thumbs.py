import cv2,numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
B='/home/user/moy-blog/brand/foto/';PN='/home/claude/edit/d1/pin/';FD='/home/claude/reels-temp/kit/fonts/'
W,H=450,771   # 150x257 в пространстве 720, x3
G8='geologica-800.ttf';G7='geologica-700.ttf'
def ft(p,s):return ImageFont.truetype(p,s)
def cov(p,cx=.5,cy=.5,z=1.0,w=W,h=H,sat=1.0):
    im=Image.open(p).convert('RGB') if isinstance(p,str) else p;s=max(w/im.width,h/im.height)*z;im=im.resize((round(im.width*s+.5),round(im.height*s+.5)),Image.LANCZOS)
    x=int((im.width-w)*cx);y=int((im.height-h)*cy);return im.crop((x,y,x+w,y+h))
def shade(im,top=.35,bot=.5):
    a=np.asarray(im).astype(np.float32);y=np.linspace(0,1,a.shape[0])[:,None,None];k=1-top*np.clip(1-y/.16,0,1)-bot*np.clip((y-.72)/.28,0,1);return Image.fromarray((a*k).astype(np.uint8))
MAXW=292
def ctext(d,t,y,f,fill='white',bg=None,stroke=0,sf='black',pad=(16,9),r=12,lh=1.18,cx=158,mw=None):
    mw=(mw or MAXW)-(2*pad[0] if bg else 0);w=max(f.getlength(l) for l in t.split('\n'))+2*stroke
    if w>mw:f=ft(f.path,int(f.size*mw/w))
    for l in t.split('\n'):
        b=d.textbbox((0,0),l,font=f,stroke_width=stroke);w=b[2]-b[0];h=f.size
        if bg:d.rounded_rectangle((cx-w/2-pad[0],y-pad[1],cx+w/2+pad[0],y+h*1.12+pad[1]),r,fill=bg)
        d.text((cx-w/2-b[0],y),l,font=f,fill=fill,stroke_width=stroke,stroke_fill=sf);y+=int(h*lh)+(2*pad[1] if bg else 0)
    return y
def ui(im,av):
    S=2;o=Image.new('RGBA',(W*S,H*S),(0,0,0,0));d=ImageDraw.Draw(o);c=(255,255,255,245)
    L=lambda p,w=5:d.line([(x*S,y*S) for x,y in p],fill=c,width=w,joint='curve')
    L([(38,22),(26,34),(38,46)],6)
    d.rounded_rectangle((402*S,24*S,430*S,46*S),5*S,outline=c,width=5);d.ellipse((410*S,29*S,422*S,41*S),outline=c,width=4)
    x=422
    # сердце
    t=np.linspace(0,2*np.pi,60);hx=x+16*np.sin(t)**3*.95;hy=432-(13*np.cos(t)-5*np.cos(2*t)-2*np.cos(3*t)-np.cos(4*t))*.95;L(list(zip(hx,hy)))
    d.arc(((x-14)*S,482*S,(x+14)*S,510*S),60,390,fill=c,width=5);L([(x+7,508),(x+14,512),(x+13,502)])
    L([(x-12,566),(x-12,556),(x-6,551),(x+10,551)]);L([(x+5,545),(x+11,551),(x+5,557)]);L([(x+12,568),(x+12,578),(x+6,583),(x-10,583)]);L([(x-5,577),(x-11,583),(x-5,589)])
    L([(x-15,624),(x+15,624),(x-1,650),(x-4,634),(x-15,624)]);L([(x-4,634),(x+15,624)])
    for k in(-9,0,9):d.ellipse(((x+k-2.4)*S,(690-2.4)*S,(x+k+2.4)*S,(690+2.4)*S),fill=c)
    o=o.resize((W,H),Image.LANCZOS);im=im.convert('RGBA');im.alpha_composite(o);d=ImageDraw.Draw(im)
    f=ft(FD+'inter-tight600.ttf',23);ctext(d,'Reels',21,f,cx=225)
    a=cov(av[0],av[1],av[2],av[3],44,44);m=Image.new('L',(176,176),0);ImageDraw.Draw(m).ellipse((0,0,175,175),fill=255);im.paste(a,(22,H-66),m.resize((44,44),Image.LANCZOS));d.ellipse((21,H-67,67,H-21),outline=(255,255,255,200),width=2)
    d.text((76,H-58),'ahmed',font=ft(FD+'inter-tight600.ttf',22),fill='white')
    d.rounded_rectangle((152,H-61,300,H-26),9,outline='white',width=2);f=ft(FD+'inter-tight600.ttf',19);d.text((226-f.getlength('Подписаться')/2,H-56),'Подписаться',font=f,fill='white')
    return im.convert('RGB')
AV=(B+'2026-11-29-ofis-zelyonoe-hudi.jpg',.62,.3,1.5)
def frame(src,i):
    c=cv2.VideoCapture(src);c.set(1,i);return Image.fromarray(cv2.cvtColor(c.read()[1],cv2.COLOR_BGR2RGB))
T={}
def add(n,im,fn=None,top=0):
    im=shade(im,.3,.42)
    if fn:fn(ImageDraw.Draw(im),im)
    T[n]=ui(im,AV)
add('day',cov(B+'2026-11-29-moskva-siti-noutbuk.jpg',.95,.5),lambda d,i:ctext(d,'мой день',86,ft(G8,62),(255,236,120),stroke=4) and ctext(d,'из жизни',160,ft(G8,62),(255,236,120),stroke=4))
add('rub',cov(B+'2026-11-29-ofis-zelyonoe-hudi.jpg',1,.45,1.12),lambda d,i:(ctext(d,'РАЗБОР',88,ft(G8,50),'black','white'),ctext(d,'ЗА 60 СЕКУНД',168,ft(G8,34),'white',(214,32,40))))
add('path',cov(B+'proshloe/proshloe-07-moskva-siti-noch.jpg',.5,.7),lambda d,i:ctext(d,'мой путь:\nс самого нуля',520,ft(G7,48),stroke=4))
add('kino',cov(PN+'car_6.png',.25,1))
add('op',cov(frame('/home/claude/edit/d1/src.mov',700),.5,.25,1.0),lambda d,i:ctext(d,'НЕПОПУЛЯРНОЕ\nМНЕНИЕ',560,ft(G8,38),'black','white',lh=1.3))
def react(d,i):
    i.paste(cov(PN+'jet2_15.png',.5,.45,1.35,W,H//2),(0,0));i.paste(cov(B+'telegram/portret-boroda/2022-08-21_1069_109.jpg',.55,.28,1.0,W,H-H//2),(0,H//2));ctext(d,'моя реакция',H//2-34,ft(G8,40),'white','black')
add('react',Image.new('RGB',(W,H)),react)
add('news',cov(PN+'news_1.png',.45,.7,1.15),lambda d,i:(ctext(d,'НОВОСТЬ ДНЯ',84,ft(G8,44),'white',(206,24,34)),))
add('pod',cov(B+'2026-11-29-podkast-studiya-chb.jpg',.2,.8,1.5),lambda d,i:ctext(d,'а как ты начал?',590,ft(G7,42),stroke=4,cx=225,mw=400))
add('method',cov(PN+'chart_24.png',.25,.4,1.1),lambda d,i:(ctext(d,'МОЙ МЕТОД',86,ft(G8,48),'black',(255,236,120)),ctext(d,'по шагам',166,ft(G7,42),stroke=4)))
add('story',cov(B+'2026-11-29-gory-govorit.jpg',.5,.75,1.35),lambda d,i:ctext(d,'история\nиз жизни',560,ft(G8,56),stroke=4,cx=215,mw=360))
add('pov',cov(PN+'p2_13.png',.72,.5,1.0),lambda d,i:ctext(d,'POV:\nты мой клиент',96,ft(G8,44),'white',(24,118,190),lh=1.2))
add('obj',cov(B+'telegram/portret-boroda/2023-03-04_1200_68.jpg',.62,.4),lambda d,i:(ctext(d,'«это дорого»',92,ft(G8,48),'black','white'),ctext(d,'отвечаю',610,ft(G8,48),stroke=4)))
add('res',cov(PN+'chart_10.png',.6,.5,1.1),lambda d,i:(ctext(d,'ДО',560,ft(G8,46),'white',(206,24,34),cx=80),ctext(d,'ПОСЛЕ',110,ft(G8,42),'white',(30,140,70),cx=225)))
def qa(d,i):
    x0,y0,x1=10,470,308;d.rounded_rectangle((x0,y0,x1,y0+84),18,fill=(28,28,30));d.rectangle((x0,y0+60,x1,y0+84),fill=(28,28,30));ctext(d,'Задай мне вопрос',y0+24,ft(G7,32));d.rounded_rectangle((x0,y0+84,x1,y0+180),18,fill='white');d.rectangle((x0,y0+84,x1,y0+104),fill='white');ctext(d,'с чего начать?',y0+108,ft(G7,36),(40,40,44))
add('qa',cov(B+'2026-11-29-uzhin-ochki.jpg',.5,.35),qa)
add('skit',cov(B+'telegram/portret-boroda/2023-07-20_1292_45.jpg',.45,.4),lambda d,i:ctext(d,'клиент: «я подумаю»\nя в этот момент:',94,ft(G7,33),'white','black',lh=1.15,pad=(12,6),cx=215,mw=400))
for _n in('news','pod','pov'):T[_n]=Image.open(f'/home/claude/edit/d2/ref_{_n}.png').convert('RGB')   # чужие рилсы из референса: мужчины, закрыто, с цифрами
if __name__=="__main__":
    K=list(T);cv2.imwrite('rf/T.jpg',cv2.cvtColor(np.vstack([np.hstack([np.asarray(T[k].resize((300,514),Image.LANCZOS)) if k else np.zeros((514,300,3),np.uint8) for k in (K+['']*16)[a:a+8]]) for a in(0,8)]),4))
