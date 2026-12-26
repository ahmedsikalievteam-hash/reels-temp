import cv2,json,numpy as np,mediapipe as mp,os,re
from mediapipe.tasks import python as P
from mediapipe.tasks.python import vision as V
lm=V.FaceLandmarker.create_from_options(V.FaceLandmarkerOptions(base_options=P.BaseOptions(model_asset_path="/home/claude/models/face_landmarker.task"),num_faces=1))
F=lambda t:int(round(t*30)); ns={"F":F,"add":lambda *a,**k:0,"row":lambda *a,**k:0,"T":0,"SL":0}
exec(open("titles.py").read(),ns); S=ns["SHOTS"]; ends=[s[0] for s in S[1:]]+[1519]; c=cv2.VideoCapture("base.mp4"); out={}
for s,e in zip(S,ends):
    if s[1]!="head": continue
    c.set(1,s[0]); L=[]
    for n in range(s[0],min(e,1519)):
        ok,f=c.read()
        if not ok: break
        if (n-s[0])%3: continue
        q=lm.detect(mp.Image(image_format=mp.ImageFormat.SRGB,data=np.ascontiguousarray(f[...,::-1])))
        if q.face_landmarks: q=q.face_landmarks[0]; L.append((q[17].y*1280,q[10].y*1280,q[1].x*720))
    a=np.array(L); out[s[0]]=[float(np.percentile(a[:,0],90)),float(np.percentile(a[:,0],10)),float(np.median(a[:,2]))]; print(s[0]/30,[round(v) for v in out[s[0]]],len(a))
json.dump(out,open("lips.json","w")); os._exit(0)
