import cv2,numpy as np
c=cv2.VideoCapture('/mnt/user-data/uploads/04d29aba-8382955739283489031.mp4');c.set(1,1126);F=[c.read()[1] for _ in range(100)]
A=np.stack(F[::1]);P=np.percentile(A,12,axis=0).astype(np.float32)
# остатки букв: низкие частоты там, где был список
G=cv2.GaussianBlur(P,(0,0),9);m=np.zeros(P.shape[:2],np.float32);cv2.fillPoly(m,[np.int32([[0,70],[330,60],[345,1280],[0,1280]])],1);m=cv2.GaussianBlur(m,(0,0),12)[...,None]
D=P*(1-m)+G*m;cv2.imwrite('plate.png',np.clip(D,0,255).astype(np.uint8));cv2.imwrite('pl.jpg',np.hstack([F[60],P.astype(np.uint8),np.clip(D,0,255).astype(np.uint8),np.clip(D*2.5,0,255).astype(np.uint8)])[:, :])
