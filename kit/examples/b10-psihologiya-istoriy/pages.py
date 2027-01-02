# правка фотографий листов: ровный шаг строк на «Человеке», край стола на «Колесе»
import cv2,numpy as np
import paperfoto as pf
i=cv2.imread("pin/pg_w.jpg"); k=4.096; X=round(973*k); y1=round(700*k); n=i.shape[1]-X
ref=i[:y1,X-n:X][:,::-1]; a=np.ones((y1,1,1),np.float32); f=round(40*k); a[-f:,0,0]=np.linspace(1,0,f); i[:y1,X:]=(ref*a+i[:y1,X:]*(1-a)).astype(np.uint8); cv2.imwrite("pin/pg_w2.png",i)
k=3.712; s=cv2.resize(cv2.imread("pin/pg_c.jpg"),None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA); h=k/2; a,sp,b=round(325*h),round(405*h),round(625*h); dy=round(44*h)
im,lb,st,ct,keep=pf.page("c"); al=np.isin(lb,keep).astype(np.uint8); d=cv2.dilate(al,cv2.getStructuringElement(2,(25,25)))
c=s[a:b].copy(); P=pf.clean(c,d[a:b].astype(np.float32),"c_shag2").astype(np.float32); m=cv2.GaussianBlur(cv2.dilate(al,np.ones((9,9),np.uint8)).astype(np.float32),(0,0),1.2)[a:b]
low=np.zeros_like(al); low[np.isin(lb,[j for j in keep if ct[j][1]>sp])]=1; w=cv2.GaussianBlur(cv2.dilate(low,np.ones((13,13),np.uint8)).astype(np.float32),(0,0),1.2)[a:b]   # строки 3–4
R=c.astype(np.float32)/np.maximum(P,1)-1; L=1+R*(m*w)[...,None]; U=1+R*(m*(1-w))[...,None]; sh=np.ones_like(L); sh[:-dy]=L[dy:]   # чернила переносим, бумага и линейки на месте
o=P*U*sh; f=np.clip(np.arange(b-a)/(20*h),0,1)[:,None,None]; s[a:b]=np.clip(o*f+c*(1-f),0,255).astype(np.uint8); cv2.imwrite("pin/pg_c2.png",cv2.resize(s,None,fx=2,fy=2,interpolation=cv2.INTER_CUBIC)); cv2.imwrite("rf/pgc.jpg",s[round(60*h):round(640*h)])
