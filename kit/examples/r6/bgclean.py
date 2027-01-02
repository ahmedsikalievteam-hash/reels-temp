import cv2,numpy as np,json
P={0:[(0,(190,888))],1:[(2.67,(190,905))],2:[(4.9,(0,1076))],3:[(7.6,(379,694))],4:[(8.8,(379,694))],5:[(9.77,(190,526))],
6:[(11.3,(379,1010)),(12.57,(0,1065))],7:[(14.43,(190,886))],8:[(16.73,(0,556))],9:[(17.53,(379,507))],10:[(18.33,(0,1280)),(20.73,(379,1280))],
11:[(21.57,(0,900)),(22.77,(379,1090))],12:[(24.63,(190,886))],13:[(27.3,(379,505)),(28.73,(0,1160))],14:[(30.0,(190,505))],
15:[(32.0,(0,590)),(34.43,(379,640))],16:[(35.13,(0,1097))],17:[(37.37,(190,886))],18:[(40.73,(379,1090))],
19:[(42.8,(0,560)),(43.9,(379,505))],20:[(45.13,(0,1140)),(46.3,(379,680)),(47.9,(190,750)),(48.3,(190,870))]}
json.dump(P,open('P.json','w'))
c=[0]+json.load(open('cuts.json'))+[1635]; c[-1]=int(50.3*30)
cap=cv2.VideoCapture('ref.mp4'); TPL=np.pad(np.load('author_tpl.npy'),((0,0),(0,0)))
icon=None
cap.set(cv2.CAP_PROP_POS_MSEC,6000); ok,f6=cap.read(); icon=cv2.cvtColor(f6[322:366,620:666],cv2.COLOR_BGR2GRAY)
import sys
for s in [int(x) for x in sys.argv[1].split(',')]:
    a,b=c[s]+2,c[s+1]-2; idx=np.linspace(a,b,min(40,b-a)).astype(int)
    fr=[];va=[]
    for i in idx:
        cap.set(cv2.CAP_PROP_POS_FRAMES,int(i)); ok,f=cap.read(); t=i/30
        pos=[p for tt,p in P[s] if tt<=t+1e-6][-1] if any(tt<=t+1e-6 for tt,_ in P[s]) else P[s][0][1]
        m=np.ones((1280,720),bool)
        x0,yb=pos
        body=np.zeros((1280,720),bool); y0=yb-406
        tb=cv2.dilate((TPL>0.25).astype(np.uint8),cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(21,21)))>0
        ys,ye=max(0,y0),min(1280,yb+6); xe=min(720,x0+341)
        body[ys:ye, x0:xe]=tb[ys-y0:ye-y0, :xe-x0]
        body[max(0,yb-8):yb+6, max(0,x0-6):min(720,x0+347)]=True
        m[body]=False
        m[905:975,:]=False                      # subtitle band
        if s in (0,): m[185:372,:]=False; m[185:430,540:720]=False         # hook
        if s in (1,7,12,17): m[335:470,:]=False   # numbered titles
        g=cv2.cvtColor(f,cv2.COLOR_BGR2GRAY)
        r=cv2.matchTemplate(g,icon,cv2.TM_CCOEFF_NORMED); _,mx,_,ml=cv2.minMaxLoc(r)
        if mx>0.55: X,Y=ml; m[max(0,Y-8):Y+80, max(0,X-45):min(720,X+90)]=False
        fr.append(f); va.append(m)
    st=np.stack(fr).astype(np.float32); vv=np.stack(va)
    st[~vv]=np.nan; bg=np.nanmedian(st,axis=0); hole=np.isnan(bg).any(2)
    cv2.imwrite(f'bg{s:02d}.png',np.nan_to_num(bg,nan=0).astype(np.uint8)); cv2.imwrite(f'hole{s:02d}.png',hole.astype(np.uint8)*255)
    print(s,round(hole.mean()*100,1),flush=True)
