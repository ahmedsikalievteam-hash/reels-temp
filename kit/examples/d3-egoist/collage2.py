# три карточки одной высоты: поля 79, зазор 12, y 86–232 (масштаб 720)
import numpy as np
from PIL import Image,ImageDraw,ImageFont
S=6;K='/home/claude/reels-temp/kit/fonts/';W,H=562,146;G=12;w=[196,170,172];X=[0,w[0]+G,w[0]+w[1]+2*G]
q=lambda v:int(round(v*S));im=Image.new('RGBA',(q(W),q(H)),(0,0,0,0));d=ImageDraw.Draw(im);ft=lambda p,s:ImageFont.truetype(K+p,q(s))
def card(i,c):d.rounded_rectangle((q(X[i]),0,q(X[i]+w[i])-1,q(H)-1),q(9),fill=c)
card(0,'white');L=["их деньги","их здоровье","их семья","их мечты","их страхи","твой блог","твой завтрак"];N=[100,90,80,70,60,5,1]
f=ft('inter-tight600.ttf',13.2)
for i,(n,t) in enumerate(zip(N,L)):
    y=q(17+i*18.6);d.text((q(10),y),str(n),font=f,fill=(130,130,138),anchor='lm');d.text((q(36),y),t,font=f,fill=(18,18,22),anchor='lm')
top,bot,cx,hw=13,136,157,32
g=[(0,(95,0,130)),(.2,(130,0,140)),(.3,(45,0,215)),(.42,(20,20,255)),(.52,(60,150,120)),(.6,(70,190,30)),(.68,(150,190,20)),(.76,(250,170,20)),(.86,(220,80,20)),(1,(190,20,10))]
a=np.asarray(im).copy();yy,xx=np.mgrid[0:a.shape[0],0:a.shape[1]].astype(np.float32);u=(yy/S-top)/(bot-top);m=(np.clip((hw*(1-u)-np.abs(xx/S-cx))*S+.5,0,1)*(u>0)*(u<1))[...,None]
c=np.stack([np.interp(u,[k[0] for k in g],[k[1][j] for k in g]) for j in range(3)],2);a[...,:3]=(a[...,:3]*(1-m)+c*m).astype(np.uint8);im=Image.fromarray(a);d=ImageDraw.Draw(im);d.ellipse((q(cx-hw),q(top-4),q(cx+hw),q(top+4)),fill=(62,0,84))
card(1,(6,6,10));x=X[1]
for y0,y1,l,v,o in((9,70,"Просмотры","1 172 481",True),(76,137,"Лайки","67 238",False)):
    d.rounded_rectangle((q(x+9),q(y0),q(x+w[1]-9),q(y1)),q(8),fill=(37,38,47),outline='white' if o else None,width=q(1.8));d.text((q(x+22),q(y0+17)),l,font=ft('inter-tight500.ttf',12.5),fill=(172,174,185),anchor='lm');d.text((q(x+21),q(y0+41)),v,font=ft('inter-tight600.ttf',25),fill='white',anchor='lm')
p=Image.open('/home/claude/edit/d1/pin/sk1_4.png').convert('L');v=np.asarray(p);ys=np.where((v<120).sum(1)>3)[0];xs=np.where((v<120).sum(0)>3)[0];p=p.crop((max(0,xs[0]-20),ys[0],min(p.width,xs[-1]+21),ys[-1]+1))
s=min(q(H*.88)/p.height,q(w[2]-20)/p.width);p=p.resize((round(p.width*s),round(p.height*s)),Image.LANCZOS);v=np.asarray(p).astype(np.float32);v=np.clip((v-18)/(np.percentile(v,75)-26),0,1)[...,None]*np.array([246,245,241.]);r_=Image.fromarray(v.astype(np.uint8))
p=Image.new('RGB',(q(w[2]),q(H)),(246,245,241));p.paste(r_,((q(w[2])-r_.width)//2,(q(H)-r_.height)//2));ox=oy=0;print('рисунок',r_.size,'из',p.size)
mk=Image.new('L',(q(w[2]),q(H)),0);ImageDraw.Draw(mk).rounded_rectangle((0,0,q(w[2])-1,q(H)-1),q(9),fill=255);im.paste(p.crop((ox,oy,ox+q(w[2]),oy+q(H))),(q(X[2]),0),mk);im.save('collage2.png')
