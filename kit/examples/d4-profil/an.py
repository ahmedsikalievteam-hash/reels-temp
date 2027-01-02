# покадровая сверка анимаций: референс сверху, наш снизу (прямо из кода, без рендера)
import sys;sys.argv=['x','none']
import numpy as np,cv2
try:import render2 as R
except SystemExit:pass
F=np.load('/tmp/ref4.npy',mmap_mode='r')
def st(a,b,cnt,y0,y1,x0,x1,w=180):
    A=[];B=[]
    for i in range(cnt):
        t=cv2.resize(np.asarray(F[a+i])[y0:y1,x0:x1],(w,int((y1-y0)*w/(x1-x0))),interpolation=cv2.INTER_CUBIC);A.append(t)
        p=R.panel(b+i).clip(0,255).astype(np.uint8);p=np.pad(p,((R.SH,1200),(0,0),(0,0)))[int(y0*1.5):int(y1*1.5),int(x0*1.5):int(x1*1.5)];B.append(cv2.resize(p,(t.shape[1],t.shape[0]),interpolation=cv2.INTER_AREA))
    return np.vstack([np.hstack(A),np.hstack(B),np.full((4,w*cnt,3),90,np.uint8)])
cv2.imwrite('an.png',np.vstack([st(155,R.F20-1,12,440,545,90,630),st(1156,R.F100-1,12,190,600,80,660),st(197,R.F_nm-1,12,180,320,60,640),st(302,R.F_l1-1,12,320,450,50,640),st(666,R.GC[0]-1,12,190,410,60,460)]))
T=[R.site(n)[:,:] for n in range(R.CT,R.P5,13)];cv2.imwrite('si.jpg',np.hstack([cv2.resize(t,(150,121)) for t in T]))
