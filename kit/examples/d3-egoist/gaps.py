import cv2,sys,numpy as np,mediapipe as mp,os,json
from mediapipe.tasks import python as P
from mediapipe.tasks.python import vision as V
lm=V.FaceLandmarker.create_from_options(V.FaceLandmarkerOptions(base_options=P.BaseOptions(model_asset_path="/home/claude/models/face_landmarker.task"),num_faces=1))
c=cv2.VideoCapture(sys.argv[1]);i=0;L=[];C=[]
while 1:
    ok,f=c.read()
    if not ok:break
    if i<236 and i%2==0:   # верх кепки в хуке: по столбцам x 200..260 и 460..520 не виден; ищу тёмное между карточками и плашкой
        g=cv2.cvtColor(f[int(233*1.5):int(253*1.5),int(170*1.5):int(550*1.5)],6);d=np.where((g<70).mean(1)>.04)[0];C.append((i,(d[0]/1.5+1) if len(d) else 22))
    if i%3==0:
        s=cv2.resize(f,(540,960));q=lm.detect(mp.Image(image_format=mp.ImageFormat.SRGB,data=np.ascontiguousarray(s[...,::-1])))
        if q.face_landmarks:L.append((i,q.face_landmarks[0][17].y*1280))
    i+=1
L=np.array(L);C=np.array(C);top=json.load(open('style.json'))['sb']-31
print('губа макс',L[:,1].max().round(1),'зазор до титра мин',(top-L[:,1].max()).round(1),[(int(a),round(top-b)) for a,b in L if top-b<20]);print('карточки→кепка мин',C[:,1].min().round(1),'кадров <15:',int((C[:,1]<15).sum()));os._exit(0)
