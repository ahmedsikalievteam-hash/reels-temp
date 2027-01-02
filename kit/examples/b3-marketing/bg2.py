import cv2,numpy as np,torch
C=cv2.imread('bg/s1_t.png');S={n:cv2.imread(f'bg/{n}_t.png') for n in('s2','s3','s4','s5')}
Q={'s4':(0,0),'s2':(360,0),'s3':(0,640)}
def poly(sc,pts):   # силуэт автора (координаты кадра 720), с запасом
    m=np.zeros((1280,720),np.uint8);cv2.fillPoly(m,[np.array(pts,np.int32)],255);return cv2.dilate(m,cv2.getStructuringElement(2,(13,13)))
# силуэт: темпоральная дисперсия + сегментация
import mediapipe as mp
from mediapipe.tasks import python as mpt
from mediapipe.tasks.python import vision as V
sg=V.ImageSegmenter.create_from_options(V.ImageSegmenterOptions(base_options=mpt.BaseOptions(model_asset_path='/tmp/seg.tflite'),output_confidence_masks=True))
BOX={'s1':(195,420,520,815),'s2':(95,275,295,540),'s3':(80,685,290,930),'s4':(405,290,615,565),'s5':(60,280,265,540)}
SIL={}
for n,(x0,y0,x1,y1) in BOX.items():
    im=(C if n=='s1' else S[n])[y0:y1,x0:x1];b=cv2.cvtColor(cv2.resize(im,None,fx=3,fy=3),cv2.COLOR_BGR2RGB)
    r=sg.segment(mp.Image(image_format=mp.ImageFormat.SRGB,data=b)).confidence_masks
    a=1-r[0].numpy_view() if len(r)>1 else r[0].numpy_view()
    a=cv2.resize(a.astype(np.float32),(x1-x0,y1-y0));m=np.zeros((1280,720),np.uint8);m[y0:y1,x0:x1]=(a>.35)*255
    SIL[n]=m
cv2.imwrite('rf/sil.jpg',np.hstack([cv2.resize(np.where(SIL[n][...,None]>0,(0,0,255),(C if n=='s1' else S[n])).astype(np.uint8)[BOX[n][1]-20:BOX[n][3]+20,BOX[n][0]-20:BOX[n][2]+20],(300,360)) for n in BOX]))
np.savez_compressed('bg/sil.npz',**SIL)
sf=cv2.SIFT_create(6000);H={}
for n,(qx,qy) in Q.items():
    q=C[qy:qy+640,qx:qx+360];mq=np.full(q.shape[:2],255,np.uint8);mq[SIL['s1'][qy:qy+640,qx:qx+360]>0]=0
    ms=255-cv2.dilate(SIL[n],np.ones((9,9)))
    k1,d1=sf.detectAndCompute(q,mq);k2,d2=sf.detectAndCompute(S[n],ms)
    g=[a for a,b in cv2.BFMatcher().knnMatch(d1,d2,k=2) if a.distance<.7*b.distance]
    M,inl=cv2.estimateAffinePartial2D(np.float32([k1[a.queryIdx].pt for a in g]),np.float32([k2[a.trainIdx].pt for a in g]),ransacReprojThreshold=1.5)
    H[n]=M;print(n,'совпало',int(inl.sum()),'из',len(g),'масштаб',round(float(np.hypot(M[0,0],M[1,0])),3),'сдвиг',M[:,2].round(1))
np.savez('bg/H.npz',**H)
