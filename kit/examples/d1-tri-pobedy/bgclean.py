import numpy as np,cv2
F=np.load('/tmp/ref_f.npy',mmap_mode='r');M=np.load('ref_masks.npy',mmap_mode='r')
C=[0,143,308,463,571,652,765,866,978,1128]
# (с кадра, x0, низ)
P={0:[(0,180,960),(47,186,991)],1:[(143,291,1088)],2:[(308,293,1130)],3:[(463,82,772),(516,60,689)],4:[(571,67,758),(619,37,797)],5:[(652,88,949)],6:[(765,98,1146),(815,60,1133)],7:[(866,300,1139)],8:[(978,70,1108)]}
E=lambda n:cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(n,n))
import sys
for s in [int(x) for x in sys.argv[1].split(',')]:
    idx=np.unique(np.linspace(C[s]+2,C[s+1]-3,16).astype(int)); st=[];va=[]
    for i in idx:
        x0,yb=[(x,y) for t,x,y in P[s] if t<=i][-1]
        if any(abs(i-t)<3 for t,_,_ in P[s]): continue
        m=(cv2.resize(np.asarray(M[i]),(720,1280))>60).astype(np.uint8); b=np.zeros_like(m)
        y0=yb-560; X0,X1=max(0,x0-(60 if s in(3,4,5,6,8) else 8)),min(720,x0+372); b[max(0,y0):yb+4,X0:X1]=m[max(0,y0):yb+4,X0:X1]
        b[yb-215:yb+5,X0:X1]=1               # плечи занимают всю ширину кадра автора
        b=cv2.dilate(b,E(23))
        if s==8: b[:690,452:]=0; b[930:,:]=np.where(np.arange(720)<x0-10,0,b[930:,:])
        if s==0: b[322:418,145:575]=1
        else: b[336:398,205:515]=1
        st.append(np.asarray(F[i]).astype(np.float32));va.append(b)
    st=np.stack(st);bad=np.stack(va)>0
    st[bad]=np.nan
    import warnings;warnings.simplefilter('ignore')
    bg=np.nanmedian(st,axis=0);hole=np.isnan(bg).any(2)
    cv2.imwrite(f'bg{s:02d}.png',np.nan_to_num(bg).astype(np.uint8));cv2.imwrite(f'hole{s:02d}.png',hole.astype(np.uint8)*255);print(s,round(hole.mean()*100,1),flush=True)
