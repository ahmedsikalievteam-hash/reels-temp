import cv2,numpy as np,glob
from PIL import Image,ImageDraw,ImageFont
from fontTools.ttLib import TTFont
c=cv2.VideoCapture('ref.mp4')
def grab(i,y0,y1):
    c.set(1,i);_,f=c.read();a=np.clip((f[y0:y1,40:680].min(2).astype(float)-95)/150,0,1);a[a<.15]=0
    ys=np.where((a>.5).sum(1)>2)[0];xs=np.where((a>.5).any(0))[0];print(i,'x',40+xs[0],40+xs[-1],'y',y0+ys[0],y0+ys[-1]);return a[ys[0]:ys[-1]+1,xs[0]:xs[-1]+1]
R=[(grab(65,915,975),'КОТОРЫЕ ГОРДЯТСЯ ТЕМ'),(grab(1080,915,975),'ЗАПОМНИ ПРАВИЛО'),(grab(1500,915,975),'ЭТО НАЗЫВАЕТСЯ')]
def draw(f,s,tr):
    im=Image.new('L',(6000,400));d=ImageDraw.Draw(im);x=60
    for ch in s:d.text((x,300),ch,font=f,fill=255,anchor='ls');x+=f.getlength(ch)+tr*f.size
    return im.crop(im.getbbox())
o=[]
for p in glob.glob('gf/*.ttf'):
    try:
        if 0x416 not in TTFont(p).getBestCmap():continue
        f=ImageFont.truetype(p,200);b=None
        for tr in(0,-.02,-.04,-.06,-.08):
            e=[];z=[]
            for a,s in R:
                im=draw(f,s,tr);h=a.shape[0];k=a.shape[1]/im.width;b2=np.asarray(im.resize((a.shape[1],max(1,round(im.height*k))),1)).astype(float)/255
                H=max(h,b2.shape[0])+4;A=np.zeros((H,a.shape[1]));A[2:2+h]=a
                e.append(min(abs(A-np.pad(b2,((q,H-b2.shape[0]-q),(0,0)))).mean() for q in range(H-b2.shape[0]+1)));z.append(200*k)
            r=(np.mean(e),p,tr,np.mean(z),np.std(z));b=r if b is None or r<b else b
        o.append(b)
    except Exception as x:pass
o.sort();[print(round(x[0],4),x[1],x[2],round(x[3],1),round(x[4],2)) for x in o[:10]]
rows=[]
for a,s in R[:2]:
    rows.append(np.pad(cv2.resize((a*255).astype(np.uint8),None,fx=3,fy=3,interpolation=2),((6,10),(0,1600-a.shape[1]*3))))
    for x in o[:4]:
        im=np.asarray(draw(ImageFont.truetype(x[1],int(x[3]*3)),s,x[2]));rows.append(np.pad(im,((6,10),(0,max(0,1600-im.shape[1]))))[:,:1600])
cv2.imwrite('rf/font.png',np.vstack(rows))
