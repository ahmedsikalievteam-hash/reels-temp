import cv2,numpy as np
def put(f,H,ox,oy,flip=False,sharp=0.0,W=720,HH=1280,k=1.5):
    im=cv2.imread(f'pin/{f}.png')
    if flip: im=im[:,::-1]
    s=H*k/im.shape[0];im=cv2.resize(im,(round(im.shape[1]*s),round(H*k)),interpolation=cv2.INTER_LANCZOS4 if s>1 else cv2.INTER_AREA)
    x,y=round(ox*k),round(oy*k);o=im[y:y+round(HH*k),x:x+round(W*k)];assert o.shape[:2]==(round(HH*k),round(W*k)),(f,o.shape,im.shape)
    if sharp:o=cv2.addWeighted(o,1+sharp,cv2.GaussianBlur(o,(0,0),2),-sharp,0)
    return o
r=put('run3_16',1400,322,112,sharp=.2).astype(np.float32);l=r.mean(2,keepdims=True);r=l+(r-l)*1.35;r=((r.clip(0,255)/255)**.86)*1.06*255;cv2.imwrite('B01.png',r.clip(0,255).astype(np.uint8))
cv2.imwrite('B02.png',put('trk3_2',1282,0,0))
cv2.imwrite('B05.png',put('pray_11',1280,0,0))
cv2.imwrite('B07.png',put('st2_4',1640,200,50))
B=np.zeros((1920,1080,3),np.uint8);old=cv2.imread('B00.png');B[:960]=old[:960]
def cov(f,w,h,cx=.5,cy=.5):
    im=cv2.imread(f'pin/{f}.png');s=max(w/im.shape[1],h/im.shape[0]);im=cv2.resize(im,(int(np.ceil(im.shape[1]*s)),int(np.ceil(im.shape[0]*s))),interpolation=cv2.INTER_AREA);x=int((im.shape[1]-w)*cx);y=int((im.shape[0]-h)*cy);return im[y:y+h,x:x+w]
from t0 import cov as cv_
B[:960,540:]=cv_('jet2_15',540,960,.5,1,1.2);B[960:,:540]=cv_('car_6',540,960,.3,1,1);B[960:,540:]=cv_('house_18',540,960,.6,.5,1)
q=B[960:,540:].astype(np.float32);l=q.mean(2,keepdims=True)/255;k=np.clip((430-np.arange(960))/90,0,1)[:,None,None]
B[960:,540:]=(q*(1-k*np.clip((l-.35)/.35,0,1)*.36)).clip(0,255).astype(np.uint8)
cv2.imwrite('B00.png',B)
