import cv2,numpy as np,mediapipe as mp,os,sys
from mediapipe.tasks import python as P
from mediapipe.tasks.python import vision as V
s=V.ImageSegmenter.create_from_options(V.ImageSegmenterOptions(base_options=P.BaseOptions(model_asset_path="/home/claude/models/seg.tflite"),output_confidence_masks=True))
def run(f,box):
    i=cv2.imread(f+".png"); H,W=i.shape[:2]; x0,y0,x1,y1=[int(v) for v in (box[0]*W,box[1]*H,box[2]*W,box[3]*H)]; c=i[y0:y1,x0:x1]
    m=s.segment(mp.Image(image_format=mp.ImageFormat.SRGB,data=np.ascontiguousarray(c[...,::-1]))).confidence_masks[0].numpy_view().squeeze()
    a=np.zeros((H,W),np.float32); a[y0:y1,x0:x1]=1-m; g=cv2.ximgproc.guidedFilter(i,a,8,80); g=np.clip((g-.35)/.4,0,1); cv2.imwrite(f+"_m.png",(g*255).astype(np.uint8)); return i,g
R=[]
for f,b in [("mb_14",(0,0,1,1)),("wa_21",(.33,.5,.68,.78)),("tr_19",(.3,.45,.72,.87)),("tr_13",(.3,.45,.72,.85)),("wa_3",(.3,.58,.7,.95))]:
    i,g=run(f,b); o=(i*g[...,None]+np.float32((0,200,0))*(1-g[...,None])).astype(np.uint8); k=500/i.shape[0]; R+= [cv2.resize(i,None,fx=k,fy=k,interpolation=cv2.INTER_AREA),cv2.resize(o,None,fx=k,fy=k,interpolation=cv2.INTER_AREA)]
cv2.imwrite("masks.jpg",np.hstack(R)); os._exit(0)
