# экран айпада: его настоящие уведомления (имена и лица закрыты) крупно и чётко, рука и борода — поверх
import cv2,numpy as np,pickle
from PIL import Image,ImageDraw,ImageFont
K=4/3
Hm=cv2.getPerspectiveTransform(np.float32([[0,0],[1194,0],[1194,834],[0,834]])*2,np.float32([[58,975],[799.5,1011.5],[920,1568],[92,1764]])*K)
SW,SH=2388,1668
def strip():
    L=[]
    for n,im in pickle.load(open('subs.pkl','rb')):
        k=1500/im.shape[1];r=cv2.resize(im,(1500,int(im.shape[0]*k)),interpolation=cv2.INTER_CUBIC);L+=[r,np.full((26,1500,3),255,np.uint8)]
    s=np.vstack(L);o=np.full((s.shape[0],SW,3),255,np.uint8);o[:,(SW-1500)//2:(SW-1500)//2+1500]=s;return np.vstack([o,o[:SH+400]])
ST=strip();N0=ST.shape[0]-SH-400
def bar():
    im=Image.new('RGB',(SW,150),(255,255,255));d=ImageDraw.Draw(im);f=ImageFont.truetype('/usr/share/fonts/opentype/inter/Inter-SemiBold.otf',62);d.text(((SW-1500)//2+10,104),'sikalievv',font=f,fill=(14,14,16),anchor='ls');x=(SW-1500)//2+10+f.getlength('sikalievv')+26;d.line([(x,78),(x+15,94),(x+30,78)],fill=(14,14,16),width=6,joint='curve');d.ellipse((x+52,76,x+70,94),fill=(255,48,64));return np.array(im)[...,::-1]
BAR=bar()
m=np.zeros((2560,1440),np.uint8);cv2.fillPoly(m,[np.int32(cv2.perspectiveTransform(np.float32([[[6,6],[SW-6,6],[SW-4,SH+12],[2,SH+16]]]),Hm)[0])],255);SM=(cv2.GaussianBlur(m,(0,0),2.)/255.).astype(np.float32)
P=cv2.perspectiveTransform(np.float32([[[1330,0],[SW,0],[SW,760],[1330,420]]]),Hm)[0];m=np.zeros((2560,1440),np.uint8);cv2.fillPoly(m,[np.int32(P)],255);HR=(cv2.GaussianBlur(m,(0,0),12)/255.).astype(np.float32)
Y0,Y1,X1=1270,2380,1260
def pos(i):
    """прокрутка пальцем: рывок и торможение"""
    y=0;t=-4
    for k,(d,a) in enumerate(((20,980),(19,1100),(21,1000),(20,1150),(22,1020),(20,980),(24,1200),(22,1000),(22,1050),(26,900),(24,1000),(24,1000),(24,900),(24,900),(24,900))):
        u=min(1,max(0,(i-t)/15));y+=a*(1-(1-u)**3);t+=d
    return y
def screen(i):
    a,b=pos(i-.55),pos(i+.05);n=max(1,min(44,int((b-a)/4)+1));S=0
    for j in range(n):
        y=int((a+(b-a)*(j+.5)/n)%N0);S=S+ST[y:y+SH].astype(np.float32)
    S=S/n;S[:150]=BAR;return S
def pad(f,i):
    """f — исходный кадр 1440x2560 (перевёрнутый)"""
    f=f.copy();yc=cv2.cvtColor(f[Y0-200:Y1,:X1],cv2.COLOR_BGR2YCrCb);h=cv2.resize(yc,None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA);sk=((h[...,1]>140)&(h[...,0]<218)).astype(np.uint8);sk[:,420:]=0
    sk=cv2.morphologyEx(sk,cv2.MORPH_OPEN,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(37,37)));n,lb,st,_=cv2.connectedComponentsWithStats(sk);hm=np.isin(lb,[k for k in range(1,n) if st[k,4]>4000]).astype(np.float32)
    raw=((h[...,1]>136)&(h[...,1]<176)&(h[...,0]<222)&(h[...,0]>34)).astype(np.uint8);raw=cv2.erode(cv2.morphologyEx(raw,cv2.MORPH_OPEN,np.ones((7,7))),np.ones((3,3)));hm=hm*cv2.morphologyEx(raw,cv2.MORPH_CLOSE,np.ones((5,5)));hm=cv2.GaussianBlur(hm,(0,0),3.2);hm=cv2.resize(hm,(X1,Y1-Y0+200))[200:,:,None];hm=np.clip(hm*1.15-.05,0,1)
    S=cv2.warpPerspective(screen(i),Hm,(1440,2560),flags=cv2.INTER_AREA)[Y0:Y1,:X1];o=f[Y0:Y1,:X1].astype(np.float32)
    S*=np.float32([.975,.955,.965])*.965
    sh=1-.10*np.linspace(0,1,Y1-Y0)[:,None,None]
    hair=np.clip((o@np.float32([.114,.587,.299])+14)/228,0,1)[...,None];hw=HR[Y0:Y1,:X1,None];S=S*sh*(1-hw+hw*hair)
    rd=cv2.resize(cv2.GaussianBlur(raw.astype(np.float32),(0,0),1.),(X1,Y1-Y0+200))[200:,:,None];M_=SM[Y0:Y1,:X1,None];o=np.where(M_>.5,o*rd+S*(1-rd),o)   # под мягким краем руки — новый экран, не старый
    HMG[0]=hm;S=S*.93;a=M_*(1-hm);f[Y0:Y1,:X1]=np.clip(o*(1-a)+S*a,0,255).astype(np.uint8);return f
SC=cv2.GaussianBlur(cv2.dilate((SM>.3).astype(np.uint8),np.ones((9,9))).astype(np.float32),(0,0),4)[...,None]
_g=[None];HMG=[None]
yy,xx=np.mgrid[0:640,0:360].astype(np.float32)*4;GM=1-.80/(1+np.exp((xx-520)/45))/(1+np.exp(-(yy-880)/60));GM*=1-.95*np.clip((xx-1240)/90,0,1)*np.clip((yy-620)/120,0,1);GM=cv2.resize(GM,(1440,2560))[...,None]
def relight(x,m):
    """лицо в тени козырька — поднять до яркости автора (щека ~112), экран не трогать"""
    p=x[520:1250,760:1260].astype(np.float32);q=m[int(520*.4):int(1250*.4),int(760*.4):int(1260*.4)];y=p@np.float32([.114,.587,.299]);sk=(p[...,2]-p[...,0]>22)&(y>35)&(y<215);v=float(np.median(y[sk])) if sk.sum()>5000 else 80.
    g=np.clip(118/max(v,30),1.1,1.95);_g[0]=g if _g[0] is None else _g[0]*.94+g*.06;sc=SC.copy();sc[Y0:Y1,:X1]*=(1-HMG[0]);G=1+(_g[0]-1)*(1-sc)*GM;z=x.astype(np.float32)*G;return np.where(z>190,190+(255-190)*(1-np.exp(-(z-190)/65)),z).astype(np.uint8)
kp=np.zeros((2560,1440),np.float32);cv2.fillPoly(kp,[np.int32(np.float32([[20,1262],[60,1254],[1130,1318],[1440,2200],[1440,2560],[0,2560],[0,1500]]))],1.);KEEP=cv2.GaussianBlur(kp,(0,0),3)
