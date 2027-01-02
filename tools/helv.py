# Helvetica Medium из свободного клона: обычный и жирный Nimbus Sans, смешанные по контуру (SDF), плюс ширина. Буквы русские и латинские.
import cv2,numpy as np
from PIL import Image,ImageDraw,ImageFont
from functools import lru_cache
K='/home/claude/reels-temp/kit/fonts/';EM=512
FR=ImageFont.truetype(K+'nimbus-sans400.otf',EM);FB=ImageFont.truetype(K+'NimbusSans-Bold.ttf',EM)
def ras(f,c,wd):
    im=Image.new('L',(EM*2,EM*2),0);ImageDraw.Draw(im).text((EM//2,int(EM*1.4)),c,font=f,fill=255,anchor='ls');a=np.array(im)
    adv=f.getlength(c);k=wd/adv;M=np.float32([[k,0,EM//2*(1-k)],[0,1,0]]);return cv2.warpAffine(a,M,(EM*2,EM*2),flags=cv2.INTER_LINEAR)
def sdf(a):
    b=(a>127).astype(np.uint8);return cv2.distanceTransform(b,cv2.DIST_L2,5)-cv2.distanceTransform(1-b,cv2.DIST_L2,5)
@lru_cache(4096)
def glyph(c,w,hs):
    r,b=FR.getlength(c),FB.getlength(c);wd=r+(b-r)*w
    s=sdf(ras(FR,c,wd))*(1-w)+sdf(ras(FB,c,wd))*w;a=np.clip(s+.5,0,1).astype(np.float32)
    if hs!=1:a=cv2.warpAffine(a,np.float32([[hs,0,EM//2*(1-hs)],[0,1,0]]),(EM*2,EM*2),flags=cv2.INTER_LINEAR)
    return a,wd*hs
def line(t,z,w=.75,hs=1.04,tr=-.07):
    """маска строки кеглем z; возвращает маску и базовую линию"""
    W=int(sum(glyph(c,w,hs)[1] for c in t)+EM*1.5);o=np.zeros((EM*2,W+EM),np.float32);x=0
    for i,c in enumerate(t):
        g,wd=glyph(c,w,hs);X=int(round(x));n=min(o.shape[1]-X,EM*2);o[:,X:X+n]=np.maximum(o[:,X:X+n],g[:,:n])
        kn=(FB.getlength(t[i:i+2])-FB.getlength(t[i])-FB.getlength(t[i+1])) if i+1<len(t) else 0
        x+=wd+kn+(tr if c!=' ' else tr*.4)*EM
    k=z/EM;return cv2.resize(o,None,fx=k,fy=k,interpolation=cv2.INTER_AREA),EM*1.4*k
