import cv2,numpy as np
from PIL import Image,ImageDraw,ImageFont
import ui
c=cv2.VideoCapture('a.mp4');F='/home/claude/reels-temp/kit/fonts/Montserrat-800.ttf'
def still(top,f,lines,y0=655):
    c.set(1,f);x=c.read()[1];z=1.0;v=cv2.resize(x[262:262+590],(1080,885),interpolation=cv2.INTER_CUBIC);o=np.zeros((1920,1080,3),np.float32);o[:1050]=np.asarray(top)[...,::-1];k=np.clip((np.arange(885)-0)/60,0,1)[:,None,None];o[1050:]=(v*k)[:870]
    im=Image.fromarray(o[...,::-1].clip(0,255).astype(np.uint8));d=ImageDraw.Draw(im)
    for t,y,s,col in lines:
        fn=ImageFont.truetype(F,int(s*1.5));w=sum(fn.getlength(h)-2.2 for h in t);X=540-w/2
        for h in t:d.text((X,y*1.5),h,font=fn,fill=col,anchor='ls',stroke_width=0);X+=fn.getlength(h)-2.2
    return im
Y=(255,214,64);WH='white'
S=[still(ui.profile(False,False,0,0),228,[("ПРОКАЧАЙ СВОЙ ПРОФИЛЬ",650,39,Y),("ЗА 5 ШАГОВ",687,39,WH)]),still(ui.pyramid(1),352,[("на 20%",682,42,WH)]),still(ui.profile(True,True,3,0),576,[("с тобой связаться",682,42,WH)]),still(ui.profile(True,True,3,3),980,[("что ты продаёшь",682,42,WH)]),still(ui.pyramid(3),1704,[("60%",682,42,WH)]),still(ui.pyramid(5,True),116,[("на 100%",682,42,WH)])]
W=Image.new('RGB',(4*500+50,909),(40,40,44))
for i,s in enumerate([S[0],S[3],S[4],S[5]]):s.save(f'rf/pv{i}.png');W.paste(s.resize((500,889),Image.LANCZOS),(10+i*508,10))
W.save('profil-primerka.jpg',quality=92)
