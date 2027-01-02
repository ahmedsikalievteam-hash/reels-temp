import cv2,sys,json,numpy as np,mediapipe as mp,os
from mediapipe.tasks import python as P
from mediapipe.tasks.python import vision as V
lm=V.FaceLandmarker.create_from_options(V.FaceLandmarkerOptions(base_options=P.BaseOptions(model_asset_path="/home/claude/models/face_landmarker.task"),num_faces=1))
k,m=int(sys.argv[1]),int(sys.argv[2]);S=[s[:2] for s in json.load(open("plan.json"))["segs"]][k::m];L=[];c=cv2.VideoCapture("src.mp4")
for a,b in S:
    c.set(1,a)
    for i in range(a,b):
        ok,f=c.read();q=lm.detect(mp.Image(image_format=mp.ImageFormat.SRGB,data=np.ascontiguousarray(f[...,::-1])))
        if q.face_landmarks:
            q=q.face_landmarks[0];L.append((i,(q[1].x*.5+(q[33].x+q[263].x)*.25)*540,(q[1].y*.5+(q[33].y+q[263].y)*.25)*960))
np.save(f"face{k}.npy",np.array(L));os._exit(0)
