import cv2,numpy as np,sys,mediapipe as mp,os
from mediapipe.tasks.python import vision,BaseOptions
p,n=int(sys.argv[1]),int(sys.argv[2]);D=vision.FaceLandmarker.create_from_options(vision.FaceLandmarkerOptions(base_options=BaseOptions(model_asset_path="/home/claude/models/face_landmarker.task"),num_faces=1))
c=cv2.VideoCapture('src.mp4');N=int(c.get(7));a,b=N*p//n,N*(p+1)//n;c.set(1,a);o=[]
for k in range(a,b):
    ok,f=c.read()
    if not ok:break
    r=D.detect(mp.Image(image_format=mp.ImageFormat.SRGB,data=cv2.cvtColor(f,4))).face_landmarks
    g=cv2.GaussianBlur(cv2.cvtColor(f,6),(5,5),0);d=(g[60:420]<85).sum(0);q=np.where(d>22)[0];h=np.where((g[:320,180:560]<95).sum(1)>14)[0]
    e=[q[0] if len(q) else 0,q[-1] if len(q) else 719,h[0] if len(h) else 300]
    if r:q=r[0];ids=(1,4,6,168,33,263);o.append([k,np.mean([q[i].x for i in ids])*720,np.mean([q[i].y for i in ids])*1280,q[17].y*1280,q[1].x*720,q[1].y*1280,*e])
    else:o.append([k,*[np.nan]*5,*e])
np.save(f'_f{p}.npy',o);os._exit(0)
