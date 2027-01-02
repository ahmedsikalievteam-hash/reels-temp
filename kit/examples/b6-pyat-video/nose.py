# прыжок лица на каждом стыке по исходным кадрам (px 720), нос matchTemplate
import cv2,json,numpy as np
K0=json.load(open("cuts0.json"))["frames"]; S0=[n for a,b in K0 for n in range(a,b)]; keep=json.load(open("keep.json")); SRC=[S0[i] for i in keep]
J=[i for i in range(1,len(SRC)) if SRC[i]!=SRC[i-1]+1 or SRC[i] in (932,1775)]; L=np.load("lips.npy"); sc=[S0[min(int(r[0]),len(S0)-1)] for r in L]
need={SRC[j-1] for j in J}|{SRC[j] for j in J}; c=cv2.VideoCapture("src.mp4"); F={}
for k in range(max(need)+1):
    ok,f=c.read()
    if k in need: F[k]=cv2.cvtColor(f,6)
import mediapipe as mp,os
from mediapipe.tasks.python import vision,BaseOptions
D=vision.FaceLandmarker.create_from_options(vision.FaceLandmarkerOptions(base_options=BaseOptions(model_asset_path="/home/claude/models/face_landmarker.task"),num_faces=1)); R=[]
def nose(g):
    r=D.detect(mp.Image(image_format=mp.ImageFormat.SRGB,data=cv2.cvtColor(g,8))); q=r.face_landmarks[0]; return np.array([np.mean([q[i].x for i in (1,4,6,168,33,263)])*720,np.mean([q[i].y for i in (1,4,6,168,33,263)])*1280])
for j in J:
    A,B=F[SRC[j-1]],F[SRC[j]]; a,b=nose(A),nose(B); x,y=map(int,a); t=A[y-70:y+80,x-70:x+70]; r=B[max(0,y-260):y+270,max(0,x-230):x+230]; m=cv2.matchTemplate(r,t,cv2.TM_CCOEFF_NORMED); _,v,_,(p,q)=cv2.minMaxLoc(m)
    R.append([j,float(b[0]-a[0]),float(b[1]-a[1]),float(p+max(0,x-230)-(x-70)),float(q+max(0,y-260)-(y-70)),float(v)])
json.dump(R,open("nose.json","w")); print(len(J)); [print(round(r[0]/30,2),[round(v) for v in r[1:5]],round(r[5],2)) for r in R]; os._exit(0)
