import warnings;warnings.simplefilter('ignore')
src=open('fix.py').read().split("R=lambda s")[0];exec(src)
from poly import pm
F=np.load('/tmp/ref_f.npy',mmap_mode='r');rng=np.random.default_rng(5)
def med(L,text=True):
    st=[];bad=[]
    for a,b,x,y,n in L:
        for i in np.linspace(a,b,n).astype(int):
            m=pm(x,y,mg=6)
            if text:m[336:398,205:515]=1
            st.append(np.asarray(F[i]).astype(np.float32));bad.append(m>0)
    st=np.stack(st);st[np.stack(bad)]=np.nan;g=np.nanmedian(st,0);h=np.isnan(g).any(2);return np.nan_to_num(g).astype(np.uint8),(h*255).astype(np.uint8)
txt=np.zeros((1280,720),np.uint8);txt[336:398,205:515]=255
# 7 камни
g,h=med([(870,974,300,1139,14)]);c=g.astype(np.float32)
row=cv2.GaussianBlur(np.repeat(np.median(c[:,110:185],1)[:,None],720,1),(0,0),2)+rng.normal(0,1.2,(1280,720,1))
hh=(h>0)&(txt==0);c[hh]=row[hh]
t=fill(c.astype(np.uint8),txt,.5,'t7.png').astype(np.float32)
# третий камень: левая половина настоящая, правая — её зеркало
L0,R0=206,540;mid=(L0+R0)//2
print('mid',mid)
sm=np.zeros((1280,720),np.uint8)
gc=np.full((1280,720),2,np.uint8);gc[:]=0;gc[600:728,196:mid+2]=3;gc[640:690,225:mid]=1;gc[h>0]=0
S=g.copy();bm=np.zeros((1,65));fm=np.zeros((1,65))
# силуэт по яркости: камень темнее неба
lum=cv2.GaussianBlur(cv2.cvtColor(g,6),(0,0),1).astype(np.float32);st=np.zeros((1280,720),np.uint8)
for x in range(L0-4,mid+1):
    ys=[y for y in range(604,725) if lum[y,x]<150 and h[y,x]==0]
    if ys: st[min(ys):max(ys)+1,x]=1
top=[];bot=[];X=[]
for x in range(L0,mid+1):
    y=np.where(st[:,x])[0]
    if len(y)>8: X.append(x);top.append(y[0]);bot.append(y[-1])
good=[k for k,x in enumerate(X) if x<330]
pt=np.poly1d(np.polyfit([X[k] for k in good if X[k]>250],[top[k] for k in good if X[k]>250],1));print('верх/низ',top[::20],bot[::20])
np.save('/tmp/st7.npy',st);np.save('/tmp/g7.npy',g);np.save('/tmp/h7.npy',h);np.save('/tmp/t7.npy',t)
# 6 лестница
g,h=med([(767,812,98,1146,10),(818,863,60,1133,10)]);fill(g,h,.6,'d06.png');cv2.imwrite('h6.png',h)
# 1 бегун
g,h=med([(146,186,291,1077,8),(200,305,291,1088,8)]);fill(g,h,.5,'c01.png')
# 2 дорожка
g,h=med([(310,461,300,1120,16)]);man=np.zeros((1280,720),np.uint8);cv2.fillPoly(man,[np.array([[160,650],[215,640],[262,640],[300,690],[335,790],[335,905],[180,905],[36,870],[30,800],[90,790],[150,790]])],255)
man=cv2.dilate(man,np.ones((9,9)));H_=np.maximum(h,man);np.save('/tmp/man.npy',H_)
Ls={'A':((8,1200),(298,495)),'B':((522,1200),(334,495)),'C':((718,864),(362,495))}
lm=np.zeros((1280,720),np.uint8)
for (x1,y1),(x2,y2) in Ls.values():
    for y in range(500,1280):
        x=x1+(x2-x1)*(y1-y)/(y1-y2);w=3+14*(y-495)/705;cv2.line(lm,(int(x-w),y),(int(x+w),y),255,1)
near=cv2.dilate(H_,np.ones((61,61)));mk=np.maximum(H_,np.where(near>0,lm,0)).astype(np.uint8)
s=fill(g,mk,.35,'t2.png').astype(np.float32);out=np.where((H_>0)[...,None],s,g.astype(np.float32))
np.save('/tmp/s2.npy',out);cv2.imwrite('rf/t2.jpg',np.hstack([g,out.astype(np.uint8),cv2.imread('d06.png'),cv2.imread('c01.png'),t.astype(np.uint8)])[400:1280])
