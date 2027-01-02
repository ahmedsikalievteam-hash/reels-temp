import cv2,json,sys,numpy as np,mediapipe as mp,os
from mediapipe.tasks.python import vision,BaseOptions
k,nk=int(sys.argv[1]),int(sys.argv[2]); K=json.load(open("cuts.json"))["frames"]; F=[f for a,b in K for f in range(a,b)]; idx=np.array_split(np.arange(len(F)),nk)[k]; need=[F[i] for i in idx]; S=set(need)
D=vision.FaceLandmarker.create_from_options(vision.FaceLandmarkerOptions(base_options=BaseOptions(model_asset_path="/home/claude/models/face_landmarker.task"),num_faces=1)); c=cv2.VideoCapture("B.mp4"); O=[]; last=-9
for f in need:
    if f!=last+1: c.set(1,f)
    im=c.read()[1]; last=f
    r=D.detect(mp.Image(image_format=mp.ImageFormat.SRGB,data=np.ascontiguousarray(im[...,::-1])))
    if r.face_landmarks:
        q=r.face_landmarks[0]; n=[1,4,6,168,33,263]; nx=np.mean([q[i].x for i in n])*720; ny=np.mean([q[i].y for i in n])*1280
        x0=int(max(0,nx-130)); g=im[:int(ny),x0:int(nx+130)].mean(2); d=(g<90).sum(1)>20; top=int(np.argmax(d)) if d.any() else -1
        O.append((f,nx,ny,q[17].y*1280,q[152].y*1280,top,im[20:80,20:80].mean(),im[20:80,640:700].mean()))
np.save(f"trk_{k}.npy",np.array(O)); os._exit(0)
