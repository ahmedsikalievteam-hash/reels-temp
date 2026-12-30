import cv2,json,numpy as np,mediapipe as mp,os
from mediapipe.tasks import python as P
from mediapipe.tasks.python import vision as V
lm=V.FaceLandmarker.create_from_options(V.FaceLandmarkerOptions(base_options=P.BaseOptions(model_asset_path="/home/claude/models/face_landmarker.task"),num_faces=1))
c=cv2.VideoCapture('src.mp4');L=[];i=0
while 1:
    ok,f=c.read()
    if not ok:break
    if i%3==0:
        q=lm.detect(mp.Image(image_format=mp.ImageFormat.SRGB,data=np.ascontiguousarray(cv2.convertScaleAbs(f,alpha=1.5)[...,::-1])))
        if q.face_landmarks:q=q.face_landmarks[0];L.append((i,q[17].y*1280,min(q[105].y,q[334].y)*1280,q[1].x*720))
    i+=1
L=np.array(L);np.save('lips.npy',L);print(len(L),np.percentile(L[:,1:],[5,50,95],axis=0).round());os._exit(0)
