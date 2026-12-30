# Повторы соседних кадров (видео дёргается). usage: dup_check.py ролик.mp4 [x0,y0,x1,y1 — область с человеком]
import cv2,sys,numpy as np
c=cv2.VideoCapture(sys.argv[1]);x0,y0,x1,y1=map(int,(sys.argv[2] if len(sys.argv)>2 else "200,200,900,900").split(","));l=None;d=[]
while 1:
    ok,f=c.read()
    if not ok:break
    q=cv2.resize(cv2.cvtColor(f[y0:y1,x0:x1],6),(180,180),interpolation=3).astype(float);d.append(abs(q-l).mean() if l is not None else 9);l=q
s=np.where(np.array(d)<.12)[0];g=[x for x in np.split(s,np.where(np.diff(s)>1)[0]+1) if len(x)]
print("кадров",len(d),"| одиночных повторов (рывки, норма 0):",sum(len(x)<4 for x in g),"| стоячие участки (картинки):",[(round(float(x[0])/30,2),round(float(x[-1])/30,2)) for x in g if len(x)>=4])
