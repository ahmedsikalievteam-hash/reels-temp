import cv2,numpy as np
from PIL import Image,ImageDraw,ImageFont
c=cv2.VideoCapture("A.mp4"); g=lambda t:(c.set(1,int(round(t*30))),c.read()[1])[1]
P=[(0.5,"00.50"),(11.3,"10.90"),(17.3,"18.50"),(28.3,"31.00"),(69.3,"85.40"),(83.8,"98.20")]; w,h=540,960; R=[]
F=ImageFont.truetype("/home/claude/fonts/Montserrat-700.ttf",30)
for t,s in P:
    a=cv2.resize(g(t),(w,h),interpolation=cv2.INTER_AREA); b=cv2.resize(cv2.imread(f"rf/st_{s}.png"),(w,h),interpolation=cv2.INTER_AREA)
    k=np.full((h+56,2*w+12,3),255,np.uint8); k[56:,:w]=a; k[56:,w+12:]=b; im=Image.fromarray(k[...,::-1]); d=ImageDraw.Draw(im); d.text((w/2,28),"автор",font=F,fill=(0,0,0),anchor="mm"); d.text((w*1.5+12,28),"мы",font=F,fill=(0,0,0),anchor="mm"); R.append(np.array(im)[...,::-1])
g_=np.full((h+56,40,3),255,np.uint8); rows=[np.hstack([R[i],g_,R[i+1]]) for i in (0,2,4)]; z=np.full((30,rows[0].shape[1],3),255,np.uint8); cv2.imwrite("rf/list.jpg",np.vstack([rows[0],z,rows[1],z,rows[2]]),[1,93])
