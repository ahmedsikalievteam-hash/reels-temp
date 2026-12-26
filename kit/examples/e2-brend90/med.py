import cv2,numpy as np
c=cv2.VideoCapture("ref.mp4")
def md(ts):
    L=[]
    for t in ts:c.set(0,t*1000);L.append(c.read()[1])
    return np.median(np.array(L),0).astype(np.uint8),L
m,L=md(np.arange(40.2,43.4,.12));cv2.imwrite("img/cards_med.png",m)
mn=np.min(np.array(L),0);cv2.imwrite("img/cards_min.png",mn.astype(np.uint8))
p,_=md(np.arange(47.95,49.6,.1));cv2.imwrite("img/men_med.png",p)
cv2.imwrite("t.png",np.hstack([cv2.resize(m[190:1000,20:400],None,fx=1.6,fy=1.6),cv2.resize(mn[190:1000,20:400].astype(np.uint8),None,fx=1.6,fy=1.6)]))
cv2.imwrite("t2.png",cv2.resize(p[110:420],None,fx=2,fy=2))
