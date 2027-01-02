# натуральный цвет: один на весь кадр, стена и человек как сняты. usage: nat.py bB|bH1|bH2
import sys,cv2,numpy as np,glob,re,subprocess
t=np.linspace(0,1,256)
def crv(k):   # мягкий контраст, света не выбиты
    x=t**k;x=x+.055*np.sin(2*np.pi*(x-.5))*-1*0+ -.030*np.sin(2*np.pi*x);return np.clip(x*.965,0,1)
yy,xx=np.mgrid[0:640,0:360].astype(np.float32);VG=1-.13*np.clip((np.hypot((xx-180)/180,(yy-300)/340)-.55)/.9,0,1)**1.3;VG=cv2.resize(VG,(1440,2560))[...,None]
def nat(f,k=1.06,g=(.965,.992,1.012),sat=1.06):
    L=crv(k);T=np.stack([np.clip(L*c,0,1)*255 for c in g],1).astype(np.float32)
    o=np.stack([T[:,j][f[...,j]] for j in range(3)],2);y=(o@np.float32([.114,.587,.299]))[...,None];o=y+(o-y)*sat
    b=cv2.GaussianBlur(o,(0,0),2.2);o=o+.28*(o-b)
    return np.clip(o*VG,0,255).astype(np.uint8)
KW={'bB':dict(k=.92),'bH2':dict(k=.92),'bH1':dict(k=.80,sat=1.10)}
# айпад: экран настоящий, закрыты только имена и лица в списке
import pad
Q=np.float32([[[300,150],[1290,150],[1290,1668],[300,1668]]])
m=np.zeros((2560,1440),np.uint8);cv2.fillPoly(m,[np.int32(cv2.perspectiveTransform(Q,pad.Hm)[0])],255);LM=(cv2.GaussianBlur(m,(0,0),8)/255.).astype(np.float32)
def ipad(f,i):
    pad.pad(f,i);h=pad.HMG[0];a=LM[...,None].copy();a[pad.Y0:pad.Y1,:pad.X1]*=(1-h)
    b=cv2.GaussianBlur(f,(0,0),5.5);return np.clip(f*(1-a)+b*a,0,255).astype(np.uint8)
if __name__=='__main__':
    n=sys.argv[1];c=cv2.VideoCapture(n+'.mp4')
    for fn in sorted(glob.glob(f'g_{n}_*.mp4'),key=lambda f:int(re.search(r'_(\d+)\.mp4',f).group(1))):
        a=int(re.search(r'_(\d+)\.mp4',fn).group(1));N=int(cv2.VideoCapture(fn).get(7));o='n'+fn
        w=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','1440x2560','-r','30','-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-c:v','libx264','-preset','veryfast','-crf','12','-g','15','-threads','1','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-color_range','tv',o],stdin=subprocess.PIPE)
        c.set(1,a)
        for k in range(N):
            x=c.read()[1]
            if n=='bH1':x=ipad(x,a+k)
            w.stdin.write(nat(x,**KW[n]).tobytes())
        w.stdin.close();w.wait();print(o,N,flush=True)
