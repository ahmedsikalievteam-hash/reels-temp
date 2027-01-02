import cv2,numpy as np,sys
from PIL import Image,ImageDraw,ImageFont
S='/tmp/claude-0/s/472538067697/scratchpad/hd/'
R=lambda i:cv2.resize(cv2.imread(S+i+'.jpg'),(1280,720),interpolation=cv2.INTER_AREA)
# россыпь фоток: чистые ячейки без текста и без раздетых
A,B,C=R('18jaz6wNpoM'),R('NMb2Z_g7vSc'),R('Aa9XnXW_It8') if 0 else None
def cell(im,x0,y0,x1,y1):
    c=im[y0:y1,x0:x1];w,h=424,357;s=max(w/c.shape[1],h/c.shape[0]);c=cv2.resize(c,None,fx=s,fy=s,interpolation=cv2.INTER_CUBIC);y=(c.shape[0]-h)//2;x=(c.shape[1]-w)//2;return c[y:y+h,x:x+w]
g=np.zeros((720,1280,3),np.uint8)
L=[cell(A,0,0,424,262),cell(A,872,0,1280,318),cell(B,858,0,1280,322),cell(A,0,420,424,720),cell(B,860,432,1280,720),cell(A,880,432,1280,720)]
for q,c in enumerate(L):x=(q%3)*428;y=(q//3)*362;g[y:y+c.shape[0],x:x+c.shape[1]]=c
g=(g*.92).astype(np.uint8);im=Image.fromarray(g[...,::-1]);sh=Image.new('L',(1280,720));f=ImageFont.truetype('/home/claude/fonts/inter.ttf',138);f.set_variation_by_axes([32,750])
ImageDraw.Draw(sh).text((640,372),'15 hobbies',font=f,fill=255,anchor='mm');m=cv2.GaussianBlur(np.asarray(sh),(0,0),14).astype(float)/255*.85;g=(np.asarray(im)*(1-m[...,None])).astype(np.uint8);im=Image.fromarray(g);ImageDraw.Draw(im).text((640,366),'15 hobbies',font=f,fill='white',anchor='mm');cv2.imwrite('cards/dump.png',np.asarray(im)[...,::-1])
# из референса: вырез 486x272 с мягким повышением чёткости
c=cv2.VideoCapture('ref.mp4')
for n,k in(('ripped2',155),('hack',300),('car',470),('spread',505),('fair',120),('stop',560)):
    fs=[]
    for d in range(-3,4):c.set(1,k+d);fs.append(c.read()[1].astype(np.float32))
    z=np.median(fs,0)[808:1075,120:601];z=cv2.resize(z,(1280,716),interpolation=cv2.INTER_LANCZOS4);b=cv2.GaussianBlur(z,(0,0),3.2);z=np.clip(z*1.75-b*.75,0,255).astype(np.uint8);cv2.imwrite(f'cards/{n}.png',cv2.resize(z,(1280,720)))

for n,i in(('float','0f6_pRAIJjI'),('cine','TFx9KF2WChY'),('sketch','pwZJcLZc3_Y'),('refuse','ZXHrPfWJcCI'),('icons','h_yQswsXwhY'),('poison','QZCpji4n444'),('fraud','t5xrgZg8qc4'),('bots','LgarA3zdif4'),('side','fxoO-3fNpq0'),('million','vMY-kC8KNtA')):cv2.imwrite(f'cards/{n}.png',R(i))

# на доске в «IDIOT PROOF» убран рисунок пожилой женщины с мешком: ровный белый фон доски
u=cv2.imread('cards/sketch.png').astype(np.float32);x0,x1,y0,y1=1046,1151,198,332;l=cv2.GaussianBlur(np.median(u[y0:y1,x0-6:x0],1)[:,None],(1,31),8).reshape(-1,1,3);r=cv2.GaussianBlur(np.median(u[y0:y1,x1:x1+4],1)[:,None],(1,31),8).reshape(-1,1,3);w=np.linspace(0,1,x1-x0)[None,:,None];u[y0:y1,x0:x1]=l*(1-w)+r*w+np.random.default_rng(2).normal(0,1.2,(y1-y0,x1-x0,1));cv2.imwrite('cards/sketch.png',u.clip(0,255).astype(np.uint8))
