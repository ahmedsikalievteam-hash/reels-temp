import cv2,numpy as np
def cov(f,w,h,cx=.5,cy=.5,z=1.0,sat=1.0,g=1.0):
    im=cv2.imread(f'pin/{f}.png');s=max(w/im.shape[1],h/im.shape[0])*z;im=cv2.resize(im,(int(np.ceil(im.shape[1]*s)),int(np.ceil(im.shape[0]*s))),interpolation=cv2.INTER_AREA if s<1 else cv2.INTER_LANCZOS4);x=int((im.shape[1]-w)*cx);y=int((im.shape[0]-h)*cy);o=im[y:y+h,x:x+w].astype(np.float32);l=o.mean(2,keepdims=True);o=l+(o-l)*sat;return (((o.clip(0,255)/255)**g)*255).astype(np.uint8)
if __name__=="__main__":
    import sys;sys.argv=['x','still','2'];import importlib;r=importlib.import_module('render')
    mp=dict(r.srcmap());cap=cv2.VideoCapture('src.mov');cap.set(1,mp[60]);_,x=cap.read();old=r.BG[0].copy();T=[]
    V=[(('jet2_15',.5,1,1.3),('car_6',.3,1,1),('house_18',.6,.5,1)),(('jet_10',.45,1,1.25),('car_7',.5,.9,1),('house2_11',.5,1,1)),(('jet2_15',.5,1,1.3),('car_6',.3,1,1),('house2_9',.6,.3,1)),(('jet_10',.45,1,1),('car_6',.3,1,1),('house_8',.5,.5,1))]
    for a,b,c in V:
        B=old.copy();B[:960,540:]=cov(a[0],540,960,*a[1:]);B[960:,:540]=cov(b[0],540,960,*b[1:]);B[960:,540:]=cov(c[0],540,960,*c[1:]);r.BG[0]=B;T.append(cv2.resize(r.frame(60,x,mp[60]),(600,1067),interpolation=cv2.INTER_AREA))
    cv2.imwrite('rf/v.jpg',np.hstack(T))
