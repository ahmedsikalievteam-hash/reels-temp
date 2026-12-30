# добор маски руки слева: отличие от чистой стены (скользящая медиана), половинное разрешение
import subprocess,numpy as np,cv2
W,H=1080,1920;X,Y0,Y1=380,480,1640;w,h=X//2,(Y1-Y0)//2
D=lambda f,p:subprocess.Popen(['ffmpeg','-v','error','-i',f,'-vf',f'crop={X}:{Y1-Y0}:0:{Y0},scale={w}:{h}:flags=area','-f','rawvideo','-pix_fmt',p,'-'],stdout=subprocess.PIPE)
a=np.frombuffer(D('raw.mp4','rgb24').stdout.read(),np.uint8).reshape(-1,h,w,3);m=np.frombuffer(D('matte.mp4','gray').stdout.read(),np.uint8).reshape(-1,h,w)
N=min(len(a),len(m));out=np.zeros((N,h,w),np.uint8);step=15;bgs={};cnt=[]
def bg(k):
    if k not in bgs:
        ix=np.arange(max(0,k-90),min(N,k+91),6);S=a[ix].astype(np.float32);M=np.stack([cv2.dilate(m[i],np.ones((25,25),np.uint8)) for i in ix])>8
        S[M]=np.nan
        with np.errstate(all='ignore'):
            import warnings;warnings.simplefilter('ignore');b=np.nanmedian(S,0)
        v=(~np.isnan(b[...,0])).astype(np.float32);b0=np.nan_to_num(b)
        num=cv2.GaussianBlur(b0*v[...,None],(0,0),40);den=cv2.GaussianBlur(v,(0,0),40)[...,None]
        b=np.where(v[...,None]>0,b0,np.where(den>1e-3,num/np.maximum(den,1e-3),np.nan))
        bgs[k]=b
        for q in list(bgs):
            if q<k-60: del bgs[q]
    return bgs[k]
for i in range(N):
    mx=m[max(0,i-2):i+3].max(0)
    if mx[:,:150].max()<60: continue
    b=bg(int(round(i/step)*step));f=a[i].astype(np.float32);ok=~np.isnan(b[...,0]);wall=ok&(cv2.dilate(mx,np.ones((41,41),np.uint8))<8)
    if wall.sum()<500: continue
    g=np.median(f[wall]/np.maximum(b[wall],1),0);d=np.abs(f-np.nan_to_num(b)*g).max(2);d[~ok]=0
    near=cv2.dilate((mx>60).astype(np.uint8),cv2.getStructuringElement(2,(95,95)))
    s=np.clip((cv2.GaussianBlur(d,(5,5),0)-14)/20,0,1)*near
    s=cv2.morphologyEx((s*255).astype(np.uint8),cv2.MORPH_OPEN,np.ones((5,5),np.uint8))
    s[:, 165:]=(s[:,165:]*np.linspace(1,0,w-165)).astype(np.uint8)
    miss=((s.astype(int)-m[i].astype(int))>70).astype(np.uint8)          # чего нет в основной маске
    core=cv2.morphologyEx(miss,cv2.MORPH_OPEN,cv2.getStructuringElement(2,(9,9)))  # тонкая кайма отпадает
    mv=np.abs(a[i].astype(np.int16)-a[max(0,i-2)].astype(np.int16)).max(2);mv2=np.abs(a[i].astype(np.int16)-a[min(N-1,i+2)].astype(np.int16)).max(2);mv=np.maximum(mv,mv2)
    nl,lb=cv2.connectedComponents(core);keep=np.zeros_like(core)
    for q in range(1,nl):
        z=lb==q
        if z.sum()>=60 and mv[z].mean()>22: keep[z]=1
    core=keep
    if not core.any(): continue
    lab,L=cv2.connectedComponents((np.maximum(s,m[i])>60).astype(np.uint8))
    zone=cv2.dilate(core,cv2.getStructuringElement(2,(17,17)))
    s=cv2.min(s,(cv2.GaussianBlur(zone.astype(np.float32),(7,7),0)*255).astype(np.uint8))
    out[i]=cv2.GaussianBlur(s,(5,5),0);cnt.append(i)
np.save('hand.npy',out);print(N,out.max())
print('кадров с добором',len(cnt),cnt[:200])
