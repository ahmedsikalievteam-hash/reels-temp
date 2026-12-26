import numpy as np,cv2
REL=np.array([(-3,4),(-3,-238),(62,-256),(76,-275),(60,-368),(36,-388),(70,-472),(103,-524),(170,-538),(250,-505),(278,-440),(316,-378),(288,-360),(272,-248),(364,-195),(364,4)])
def pm(x0,yb,dx=0,dy=0,mg=7):
    m=np.zeros((1280,720),np.uint8);p=REL.copy();h=p[:,1]<-262;p[h]+=np.array([dx,dy]);cv2.fillPoly(m,[p+np.array([x0,yb])],1);return cv2.dilate(m,cv2.getStructuringElement(2,(2*mg+1,)*2))
