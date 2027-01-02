# сдвиг айпада по кадрам хука относительно кадра t=5 с (зеркально развёрнутого)
import cv2,json,numpy as np
cv2.setNumThreads(2); K=json.load(open("cuts.json"))["frames"]; F=[f for a,b in K for f in range(a,b) if f<480]
c=cv2.VideoCapture("B.mp4"); o=cv2.ORB_create(1500); bf=cv2.BFMatcher(cv2.NORM_HAMMING,True)
m=np.zeros((1280,720),np.uint8); m[1120:1275,20:715]=255; m[860:900,420:530]=255; m[630:1060,600:640]=255
def g(s):
    c.set(1,s); return cv2.cvtColor(cv2.flip(c.read()[1],1),6)
k0,d0=o.detectAndCompute(g(150),m); R={}; c.set(1,F[0]); last=F[0]-1
for f in F:
    if f!=last+1: c.set(1,f)
    im=cv2.cvtColor(cv2.flip(c.read()[1],1),6); last=f; k,d=o.detectAndCompute(im,m); M=sorted(bf.match(d0,d),key=lambda q:q.distance)[:250]
    A,inl=cv2.estimateAffinePartial2D(np.float32([k0[q.queryIdx].pt for q in M]),np.float32([k[q.trainIdx].pt for q in M]),ransacReprojThreshold=2.5); R[f]=A
V=np.array([R[f].ravel() for f in F]); from scipy.ndimage import median_filter,gaussian_filter1d
json.dump({str(f):v.tolist() for f,v in zip(F,V)},open("ipad.json","w")); print(len(F),"сдвиг x",V[:,2].min().round(1),V[:,2].max().round(1),"y",V[:,5].min().round(1),V[:,5].max().round(1),"масштаб",V[:,0].min().round(3),V[:,0].max().round(3))
