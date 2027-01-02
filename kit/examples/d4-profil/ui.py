import numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
Q=3;K='/home/claude/reels-temp/kit/fonts/';W,H=720,700;B='/home/user/moy-blog/brand/foto/'
q=lambda *v:tuple(int(round(x*Q)) for x in v)
def ft(s,w=400,f='inter-var-opsz.ttf'):
    t=ImageFont.truetype(K+f,int(round(s*Q)))
    try:
        ax=t.get_variation_axes();t.set_variation_by_axes([({b'Weight':w}.get(a['name'],min(max(s,a['minimum']),a['maximum']))) for a in ax])
    except OSError:pass
    return t
def txt(d,x,y,t,f,fill,tr=0,anchor='lm'):
    w=sum(f.getlength(c)+tr*Q for c in t)-tr*Q;x=x*Q-(w/2 if anchor=='mm' else 0)
    for c in t:d.text((x,y*Q),c,font=f,fill=fill,anchor='lm');x+=f.getlength(c)+tr*Q
    return w/Q
def circle(im,src,cx,cy,r,box=None):
    p=Image.open(src).convert('RGB') if isinstance(src,str) else src
    if box:p=p.crop(box)
    s=int(2*r*Q);p=p.resize((s,s),Image.LANCZOS);m=Image.new('L',(s*2,s*2),0);ImageDraw.Draw(m).ellipse((0,0,2*s-1,2*s-1),fill=255);im.paste(p,(int((cx-r)*Q),int((cy-r)*Q)),m.resize((s,s),Image.LANCZOS))
AV=B+'avatar/2027-01-01-avatar-1-studiya-svet-v1.0.jpg';WT=(250,250,252);GR=(150,152,160);BL=(122,140,255)
BIO=["Продажи через блог","13 млн ₽ на блоге в 7 тыс. подписчиков","напиши «БЛОГ», пришлю тест на минуту"]
def profile(av=True,name=True,bio=3,hl=3,stats=None):
    im=Image.new('RGB',q(W,H),(0,0,0));d=ImageDraw.Draw(im)
    if av:d.ellipse(q(69.5,183.5,190.5,304.5),outline=(120,122,132),width=int(2*Q));circle(im,AV,130,244,57,(70,40,730,700))
    else:
        d.ellipse(q(73,187,187,301),fill=(98,99,104));m=Image.new('L',im.size,0);e=ImageDraw.Draw(m);e.ellipse(q(111,207,149,245),fill=255);e.ellipse(q(93,252,167,336),fill=255);c=Image.new('L',im.size,0);ImageDraw.Draw(c).ellipse(q(73,187,187,301),fill=255);im.paste((214,214,218),(0,0),Image.composite(m,Image.new('L',im.size,0),c))
    txt(d,210,217,"sikalievv",ft(29,700),WT,-.4)
    if name:txt(d,210,250,"Ахмед | маркетинг и продажи",ft(21,600),WT,-.35)
    else:txt(d,210,250,"имя | чем занимаешься",ft(21,300),(205,206,212),-.2)
    for x,t in zip((210,328,500),stats or ()):txt(d,x,294,t,ft(19,300),WT,-.5)
    for i,t in enumerate(["1 — чем ты полезен","2 — твои результаты","3 — как с тобой связаться"]):
        y=340+i*29;txt(d,80,y,BIO[i] if i<bio else t,ft(20,450 if i<bio else 300),WT if i<bio else GR,-.25)
    d.rounded_rectangle(q(73,443,352,481),8*Q,fill=(44,74,222));d.rounded_rectangle(q(364,443,647,481),8*Q,fill=(38,42,50))
    txt(d,212,462,"Подписаться",ft(18,650),WT,0,'mm');txt(d,505,462,"Сообщение",ft(18,650),WT,0,'mm')
    for i,(cx,t) in enumerate(zip((113,221,329),("Кто я","Кейсы","Продукт"))):
        cy=543
        if i<hl:
            d.ellipse(q(cx-41,cy-41,cx+41,cy+41),outline=(150,152,162),width=int(2.2*Q))
            if i==0:circle(im,B+'2026-11-29-gory-govorit.jpg',cx,cy,35.5,(190,440,630,880))
            else:
                p=Image.new('RGB',(600,600),(245,245,247) if i==1 else (208,30,36));e=ImageDraw.Draw(p);g=lambda s,w:(lambda f:f)(ImageFont.truetype(K+'Montserrat-800.ttf',s))
                if i==1:e.text((300,250),"1,17",font=g(190,0),fill=(15,15,20),anchor='mm');e.text((300,400),"млн",font=g(110,0),fill=(15,15,20),anchor='mm')
                else:e.text((300,300),"БЛОГ",font=g(158,0),fill='white',anchor='mm')
                circle(im,p,cx,cy,35.5)
            txt(d,cx,598,t,ft(17.5,450),WT,0,'mm')
        else:
            d.ellipse(q(cx-37,cy-37,cx+37,cy+37),fill=(18,20,58),outline=(70,76,150),width=int(1.4*Q));txt(d,cx,cy,("КТО ТЫ?","КЕЙСЫ","ПРОДУКТ")[i],ft(13.2,600),(226,228,245),0,'mm')
    return im.resize((1080,1050),Image.LANCZOS)
C=[((118,62,214),(86,40,176)),((84,72,226),(58,48,186)),((54,106,236),(34,74,196)),((38,168,214),(20,120,176)),((96,206,255),(40,150,240))]
def pyramid(n,full=False):
    im=Image.new('RGB',q(W,H),(0,0,0));d=ImageDraw.Draw(im);top,bot,cx,hw=196,566,360,268;g=5;lv=[566,498,430,362,294,196];k=lambda y:hw*(y-top)/(bot-top)
    for i in range(5):
        y1,y0=lv[i],lv[i+1]+(g if i<4 else 0);P=[(cx-k(y0),y0),(cx+k(y0),y0),(cx+k(y1),y1),(cx-k(y1),y1)];m=Image.new('L',im.size,0);ImageDraw.Draw(m).polygon([q(*p) for p in P],fill=255)
        on=full or i<n
        if on:
            a,b=((70,190,255),(16,120,240)) if full else C[i];t=np.linspace(0,1,im.height)[:,None,None];u=np.clip((t*H-y0)/(y1-y0),0,1);v=np.array(a)*(1-u)+np.array(b)*u;im.paste(Image.fromarray(np.broadcast_to(v,(im.height,im.width,3)).astype(np.uint8)),(0,0),m);d=ImageDraw.Draw(im);d.line([q(*P[0]),q(*P[1])],fill=tuple(min(255,c+70) for c in a),width=int(1.6*Q))
            if not full:
                s=f"{20*(i+1)}%";txt(d,cx,(y0+y1)/2+(12 if i==4 else 0),s,ft(30,750),WT,-.5,'mm')
        else:im.paste((21,21,24),(0,0),m);d=ImageDraw.Draw(im);d.line([q(*p) for p in P+[P[0]]],fill=(46,46,52),width=int(1.2*Q))
    if full:txt(d,cx,432,"100%",ft(82,800),WT,-2,'mm')
    return im.resize((1080,1050),Image.LANCZOS)
