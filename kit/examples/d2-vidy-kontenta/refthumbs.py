import cv2,numpy as np
F=np.load('/tmp/ref2.npy',mmap_mode='r')
R={'news':((373,376),345,868,502,1134),'pod':((405,412),463,868,625,1134),'pov':((888,896),80,870,227,1137)}
for n,(fr,x0,y0,x1,y1) in R.items():
    best=max(range(*fr),key=lambda f:cv2.Laplacian(cv2.cvtColor(np.asarray(F[f])[y0:y1,x0:x1],6),cv2.CV_64F).var())
    im=(np.mean([np.asarray(F[f])[y0:y1,x0:x1].astype(np.float32) for f in range(890,897)],0).astype(np.uint8) if n=='pov' else np.asarray(F[best])[y0:y1,x0:x1]);h,w=im.shape[:2];s=max(450/w,771/h);im=cv2.resize(im,None,fx=s,fy=s,interpolation=cv2.INTER_LANCZOS4)
    im=im[(0 if n=='pov' else (im.shape[0]-771)//2):][:771,(im.shape[1]-450)//2:][:,:450];im=cv2.bilateralFilter(im,7,14,5);a=.3 if n=='pov' else .5;im=cv2.addWeighted(im,1+a,cv2.GaussianBlur(im,(0,0),2.2),-a,0);cv2.imwrite(f'ref_{n}.png',im);print(n,best,im.shape)
