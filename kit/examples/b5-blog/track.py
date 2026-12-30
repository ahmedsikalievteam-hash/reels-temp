import cv2,numpy as np
from concurrent.futures import ProcessPoolExecutor as P
def run(a):
    k0,k1=a;c=cv2.VideoCapture('src.mp4');c.set(1,k0);o=[]
    from numpy import load
    T=load('tpl.npy')
    for k in range(k0,k1):
        ok,f=c.read()
        if not ok:break
        g=cv2.cvtColor(f,6);s=cv2.resize(g,(360,640),interpolation=3);b=(-1,)
        for z in(.92,1,1.08):
            t=cv2.resize(T,None,fx=z,fy=z);m=cv2.matchTemplate(s[60:420],t,cv2.TM_CCOEFF_NORMED);_,v,_,(x,y)=cv2.minMaxLoc(m)
            if v>b[0]:b=(v,(x+t.shape[1]/2)*2,(y+60+t.shape[0]/2)*2)
        hair=(g[:300,200:520]<95).sum(1);h=np.where(hair>14)[0];o.append((*b,h[0] if len(h) else 300))
    return o
if __name__=='__main__':
    c=cv2.VideoCapture('src.mp4');c.set(1,1000);g=cv2.resize(cv2.cvtColor(c.read()[1],6),(360,640),interpolation=3);cv2.imwrite('rf/tp.png',g[130:330,85:250]);np.save('tpl.npy',g[165:290,100:235]);N=int(c.get(7));E=[N*q//4 for q in range(5)]
    with P(4) as e:R=np.array(sum(e.map(run,zip(E,E[1:])),[]))
    np.save('track.npy',R);print(R.shape,'совпадение мин/мед',R[:,0].min().round(2),np.median(R[:,0]).round(2));print('x',np.percentile(R[:,1],[0,5,50,95,100]),'y',np.percentile(R[:,2],[0,5,50,95,100]),'волосы',np.percentile(R[:,3],[0,1,5,50,95]))
