import cv2,numpy as np
K=lambda n:cv2.getStructuringElement(2,(n,n))
def matte(f):
    """чёрный капюшон на светлой стене: фон = светлые области, связанные с краями кадра; край — по яркости"""
    L=cv2.cvtColor(f,6).astype(np.float32);Ls=cv2.GaussianBlur(L,(0,0),.7)
    b=(Ls>92).astype(np.uint8);n,lab,st,_=cv2.connectedComponentsWithStats(b,connectivity=4)
    ids=(set(lab[0])|set(lab[:900,0])|set(lab[:900,-1]))-{0};bg=np.isin(lab,[i for i in ids if st[i,4]>60]).astype(np.uint8)
    bg[1000:]=0
    w=cv2.blur(L*bg,(41,41))/(cv2.blur(bg.astype(np.float32),(41,41))+1e-4)   # яркость стены рядом
    near=cv2.dilate(bg,K(11));lo=52.;hi=np.maximum(w*.86,96)
    a=np.where(near>0,1-np.clip((L-lo)/(hi-lo),0,1),1.);a[(bg>0)&(L>hi)]=0
    a=np.clip((a-.12)/.80,0,1);a=np.where(cv2.erode(bg,K(5))>0,0,a)
    d=cv2.erode(f,K(9));e=cv2.dilate(bg,K(9))>0   # у края берём тёмный цвет ткани — без светлой каймы
    g=np.where(e[...,None],np.minimum(f,cv2.GaussianBlur(d,(0,0),1.5)+6),f)
    return a.astype(np.float32),g
if __name__=='__main__':
    c=cv2.VideoCapture('src.mp4');o=[];bgc=cv2.resize(cv2.imread('bg/s3.png'),(720,1280))
    for t in(1,9,25,40,55,69):
        c.set(0,t*1000);_,f=c.read();a,g=matte(f);x=g*a[...,None]+np.array([60,200,60])*(1-a[...,None]);o.append(cv2.resize(x[90:1010],(330,422),interpolation=3))
    cv2.imwrite('rf/matte.png',np.hstack(o))
    P=None;d=[];c.set(1,300)
    for i in range(90):
        _,f=c.read();a,_=matte(f);d.append(a[100:900].mean())
    print('площадь маски, разброс %',round(100*np.std(np.diff(d))/np.mean(d),3))
