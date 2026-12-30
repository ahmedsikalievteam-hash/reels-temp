# карточки YouTube (как в референсе): кадр — оригинальное превью, подпись — по-русски; портреты
import cv2,numpy as np
from PIL import Image,ImageDraw,ImageFont
v=cv2.imread("pin/v2.jpg"); o=v.copy(); v[55:150,372:1225]=(255,255,255); a=o[55:150,388:758]; b=o[55:150,1036:1204]; x=798-(370+14+168)//2; v[55:150,x:x+370]=a; v[55:150,x+384:x+552]=b; cv2.imwrite("pin/v2c.jpg",v,[1,97])
T=[("v1.jpg",["Как построить личный бренд (полный курс)"],"1,6 млн","1 год назад","6:22:28",.12),
   ("v2c.jpg",["Самый ценный урок по YouTube,","который ты увидишь"],"862 тыс.","1 месяц назад","35:49",.10),
   ("v3.jpg",["Как вырастить личный бренд,","за которым идут толпами"],"57 тыс.","5 месяцев назад","16:10",.10),
   ("v4.jpg",["Дай мне 9 минут, и ты станешь рассказывать","истории на 176% лучше"],"3,5 млн","1 год назад","8:59",1.0),
   ("v5.jpg",["Как на самом деле работают алгоритмы","соцсетей (и как их обыграть)"],"1,1 млн","6 месяцев назад","17:21",.75)]
Z=4; CW,IW,PAD=352,332,10; IH=round(IW*9/16); CH=PAD+IH+63      # размеры в масштабе 720
F=lambda n,s: ImageFont.truetype(f"fnt/Roboto-{n}.ttf",int(s*Z))
for k,(f,tt,vw,ag,du,pr) in enumerate(T,1):
    c=Image.new("RGB",(CW*Z,CH*Z),(27,27,27)); im=Image.open("pin/"+f).convert("RGB").resize((IW*Z,IH*Z),Image.LANCZOS); d=ImageDraw.Draw(im)
    fd=F("Medium",9); w=fd.getlength(du)/Z; d.rounded_rectangle([(IW-w-15)*Z,(IH-24)*Z,(IW-6)*Z,(IH-9)*Z],3*Z,fill=(20,20,20)); d.text(((IW-w/2-10.5)*Z,(IH-16.5)*Z),du,font=fd,fill="white",anchor="mm")
    d.rectangle([0,(IH-3)*Z,IW*Z,IH*Z],fill=(120,120,120)); d.rectangle([0,(IH-3)*Z,int(IW*pr*Z),IH*Z],fill=(255,0,51))
    m=Image.new("L",im.size,0); ImageDraw.Draw(m).rounded_rectangle([0,0,IW*Z-1,IH*Z-1],8*Z,fill=255); c.paste(im,(PAD*Z,PAD*Z),m); d=ImageDraw.Draw(c); y=PAD+IH; ft=F("Medium",13.5)
    for i,t in enumerate(tt):
        assert ft.getlength(t)/Z<=IW-14,(t,ft.getlength(t)/Z); d.text((PAD*Z,(y+20+i*17-(0 if len(tt)>1 else -4))*Z),t,font=ft,fill=(241,241,241),anchor="ls")
    ym=y+(54 if len(tt)>1 else 44); fm=F("Regular",11); d.polygon([((PAD+1)*Z,(ym-8)*Z),((PAD+1)*Z,(ym)*Z),((PAD+8)*Z,(ym-4)*Z)],outline=(170,170,170),width=Z); d.text(((PAD+13)*Z,ym*Z),f"{vw}   {ag}",font=fm,fill=(170,170,170),anchor="ls")
    for j in range(3): d.ellipse([(CW-14)*Z,(y+10+j*5)*Z,(CW-11.4)*Z,(y+12.6+j*5)*Z],fill=(241,241,241))
    c.save(f"card{k}.png")
print(CW,CH)
