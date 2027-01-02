import cv2,numpy as np
U="/root/.claude/uploads/74233e2b-d946-5470-9241-4e0b35958f87/";S=1.5
a,b,c=[cv2.imread(U+n+"-image.jpg") for n in("d94b271c","331ea53e","4d3023d5")]
def rs(im,w,h):return cv2.resize(im,(round(w*S),round(h*S)),interpolation=cv2.INTER_AREA if im.shape[1]>w*S else cv2.INTER_CUBIC)
cv2.imwrite("as/card_.png",rs(cv2.imread("as/card.png"),360,238));cv2.imwrite("as/strip_.png",rs(cv2.imread("as/strip.png"),476,114))
# лента пробных: два скрина в одну длинную
st=np.vstack([a[342:2240],b[572:2250]]);cv2.imwrite("as/seam.png",st[1500:2400]);SW=236;k=SW*S/1179
st=cv2.resize(st,None,fx=k,fy=k,interpolation=cv2.INTER_AREA);np.save("as/scroll.npy",st)
IW,IH=round(320*S),round(240*S)
bg=cv2.resize(c[300:300+int(1179*IH/IW)],(IW,IH),interpolation=cv2.INTER_AREA);bg=(cv2.GaussianBlur(bg,(0,0),3)*.22).astype(np.uint8)
hd=cv2.resize(a[178:312],None,fx=k,fy=k,interpolation=cv2.INTER_AREA);bt=cv2.resize(a[2250:2440],None,fx=k,fy=k,interpolation=cv2.INTER_AREA)
fr=bg.copy();x0=(IW-round(SW*S))//2;y0=12;hh,ww=hd.shape[:2];sh=np.full((IH-y0,ww,3),255,np.uint8);sh[6:6+hh]=hd;sh[-bt.shape[0]:]=bt
m=np.zeros((IH-y0,ww),np.uint8);r=22;cv2.rectangle(m,(r,0),(ww-r-1,IH),255,-1);cv2.rectangle(m,(0,r),(ww,IH),255,-1);[cv2.circle(m,(x,r),r,255,-1,cv2.LINE_AA) for x in(r,ww-r-1)];m=m[...,None]/255.
fr[y0:,x0:x0+ww]=(fr[y0:,x0:x0+ww]*(1-m)+sh*m).astype(np.uint8);np.save("as/frame.npy",fr);g0=y0+6+hh;g1=IH-bt.shape[0];print("окно",g1-g0,"лента",st.shape,"x0",x0);np.save("as/geo.npy",[x0,g0,g1])
t=fr.copy();t[g0:g1,x0:x0+ww]=st[:g1-g0,:ww];cv2.imwrite("as/grid_.png",t)
# превью ролика 175 тыс.
p=c[1625:2319,394:785];p=rs(p,204,204*p.shape[0]/p.shape[1]);cv2.imwrite("as/prev_.png",p);print("превью",p.shape)
q=cv2.imread("pin/"+__import__("glob").glob("pin/a6*",root_dir="/home/claude/edit/e4")[0][4:]) if 0 else None
import glob;print(glob.glob("pin/*.jpg")+glob.glob("pin/*.png"))
k5=cv2.imread("kon/k5-01.jpg")
