import cv2,numpy as np
from PIL import Image,ImageDraw,ImageFont
F=np.load('/tmp/ref4.npy',mmap_mode='r');P=[(14,.5),(162,5.5),(610,20.8),(985,37),(1380,53),(1430,59.6)];w,h=405,720;W=6*w+7*14;S=Image.new('RGB',(W,2*h+156),(24,24,28));d=ImageDraw.Draw(S);f=ImageFont.truetype('/home/claude/reels-temp/kit/fonts/Montserrat-700.ttf',36)
d.text((16,12),'АВТОР',font=f,fill='white');d.text((16,h+88),'МЫ',font=f,fill='white')
for i,(a,t) in enumerate(P):
    x=14+i*(w+14)
    for y,im in((66,np.asarray(F[a])),(h+142,cv2.imread(f'rf/s_{t:05.2f}.jpg'))):S.paste(Image.fromarray(cv2.resize(im,(w,h),interpolation=cv2.INTER_AREA)[...,::-1]),(x,y))
S=S.crop((0,0,W,2*h+156));S.save('list-avtor-i-my.jpg',quality=93)
