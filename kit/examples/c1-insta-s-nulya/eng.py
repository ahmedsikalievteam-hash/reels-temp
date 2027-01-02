import cv2,numpy as np,json,subprocess,pickle,glob
from PIL import Image,ImageDraw,ImageFont,ImageFilter
W,HH=1080,1920;K='/home/claude/reels-temp/kit/fonts/'
SANS,SER=K+'NimbusSans-Bold.ttf',K+'nsd_italic.ttf'
_f={}
def font(p,z):
    if (p,z) not in _f:_f[p,z]=ImageFont.truetype(p,z)
    return _f[p,z]
_c={}
def text(t,z,fill=(255,255,255),p=SANS,tr=-.055,st=0,shadow=0):
    key=(t,z,fill,p,tr,st,shadow)
    if key in _c:return _c[key]
    f=font(p,z)
    if p==SER:tr=-.03 if tr==-.055 else tr;st=max(st,1)
    w=sum(f.getlength(c)+tr*z for c in t);P=40
    im=Image.new('RGBA',(int(w)+2*P+30,int(z*1.7)+2*P),fill+(0,));d=ImageDraw.Draw(im);x=P
    for i,c in enumerate(t):
        d.text((x,P+z*.1),c,font=f,fill=fill+(255,),stroke_width=st,stroke_fill=fill+(255,));k=f.getlength(t[i:i+2])-f.getlength(t[i+1:i+2]) if i+1<len(t) else f.getlength(c);x+=k+tr*z
    a=np.array(im).astype(np.float32);al=a[...,3]/255
    ys,xs=np.where(al>.05);x0,x1,y0,y1=xs.min(),xs.max()+1,ys.min(),ys.max()+1
    # по горизонтали — краска букв, по вертикали — строка целиком
    base=int(P+z*.1);pad=24;X0,X1=max(0,x0-pad),min(al.shape[1],x1+pad);Y0,Y1=max(0,base-6),min(al.shape[0],int(base+z*1.5)+pad)
    al=al[Y0:Y1,X0:X1];rgb=np.ones(al.shape+(3,),np.float32)*np.array(fill[::-1],np.float32)
    if shadow:
        sh=cv2.GaussianBlur(np.pad(al,((0,6),(0,0)))[:al.shape[0]],(0,0),shadow)*.75;sh2=cv2.GaussianBlur(al,(0,0),3)*.55;sh=np.clip(np.maximum(sh,sh2),0,1)
        A=al+sh*(1-al);rgb=rgb*(al/np.maximum(A,1e-4))[...,None];al=A
    _c[key]=(rgb,al);return _c[key]
def spr(im):  # PIL RGBA -> спрайт
    a=np.array(im.convert('RGBA')).astype(np.float32);return a[...,2::-1].copy(),a[...,3]/255
def put(F,s,cx,cy,sc=1.,op=1.,blur=0.,dy=0):
    rgb,al=s
    if op<=0:return
    if abs(sc-1)>.002:
        h,w=al.shape;nw,nh=max(1,round(w*sc)),max(1,round(h*sc));it=cv2.INTER_AREA if sc<1 else cv2.INTER_LINEAR;rgb=cv2.resize(rgb*al[...,None],(nw,nh),interpolation=it);al=cv2.resize(al,(nw,nh),interpolation=it);rgb=rgb/np.maximum(al,1e-3)[...,None]
    if blur>.3:
        p=rgb*al[...,None];p=cv2.GaussianBlur(p,(0,0),blur);al=cv2.GaussianBlur(al,(0,0),blur);rgb=p/np.maximum(al,1e-3)[...,None]
    h,w=al.shape;fx,fy=cx-w/2,cy+dy-h/2;x,y=int(round(fx)),int(round(fy))
    a,b,c,d=max(0,x),max(0,y),min(F.shape[1],x+w),min(F.shape[0],y+h)
    if c<=a or d<=b:return
    al2=(al[b-y:d-y,a-x:c-x]*op)[...,None];F[b:d,a:c]=F[b:d,a:c]*(1-al2)+rgb[b-y:d-y,a-x:c-x]*al2
ease=lambda x:1-(1-min(1,max(0,x)))**3
def back(x,s=1.6):
    x=min(1,max(0,x))-1;return 1+(s+1)*x**3+s*x*x
def pop(i,n=5):  # появление слова: быстро, с лёгким отскоком
    return .86+.14*back(i/n),min(1,(i+1)/2.5)
def white():return np.full((HH,W,3),255,np.float32)
def black():return np.zeros((HH,W,3),np.float32)+2
def rr(w,h,r,fill,ss=3):
    im=Image.new('RGBA',(w*ss,h*ss),(0,0,0,0));ImageDraw.Draw(im).rounded_rectangle((0,0,w*ss-1,h*ss-1),r*ss,fill=fill);return im.resize((w,h),Image.LANCZOS)
def shadowed(im,sig=26,off=16,op=.28):
    P=sig*3;w,h=im.size;A=Image.new('L',(w+2*P,h+2*P),0);A.paste(im.split()[3],(P,P+off));A=A.filter(ImageFilter.GaussianBlur(sig)).point(lambda v:int(v*op));o=Image.new('RGBA',A.size,(0,0,0,0));o.putalpha(A);o.alpha_composite(im,(P,P));return o
def pt(d,xy,t,z,fill,p=SANS,tr=-.03,anchor='ls'):
    f=font(p,z);w=sum(f.getlength(c)+tr*z for c in t);x,y=xy
    if anchor[0]=='m':x-=w/2
    for c in t:d.text((x,y),c,font=f,fill=fill,anchor='ls');x+=f.getlength(c)+tr*z
    return x
class Cam:
    """кадр с Ахмедом: лицо по центру, цветокоррекция, лёгкий наезд"""
    def __init__(s,f,trk,edges):
        s.c=cv2.VideoCapture(f);s.i=-1;s.fr=None;x=trk[:,0]*4;y=trk[:,1]*4;n=len(x);s.X=np.zeros(n);s.Y=np.zeros(n)
        for a,b in zip(edges,edges[1:]):
            for v,o in((x,s.X),(y,s.Y)):
                z=v[a:b];g=18;k=np.exp(-.5*(np.arange(-3*g,3*g+1)/g)**2);k/=k.sum();o[a:b]=np.convolve(np.pad(z,3*g,'edge'),k,'valid')
        t=np.linspace(0,1,256);c=t+.055*np.sin(2*np.pi*(t-.5))*1.0;c=np.clip(c,0,1)
        s.lut=np.stack([np.clip((c*.985)*255,0,255),np.clip(c*255,0,255),np.clip((c*1.012)*255,0,255)],1).astype(np.uint8)[None]
        yy,xx=np.mgrid[0:HH,0:W];r=np.sqrt(((xx-W/2)/(W*.78))**2+((yy-HH*.46)/(HH*.68))**2);s.v=(1-.34*np.clip(r-.45,0,1)**1.4)[...,None].astype(np.float32)
    def get(s,i):
        if i>s.i+40 or i<s.i:s.c.set(1,i);s.i=i-1
        while s.i<i:
            r,s.fr=s.c.read();s.i+=1
            assert r,i
        return s.fr
    def frame(s,i,z=1.06,mb=0):
        f=s.get(i);z0=.75*z;tx=540-s.X[i]*z0;ty=800-s.Y[i]*z0
        tx=min(0,max(W-1440*z0,tx));ty=min(0,max(HH-2560*z0,ty))
        o=cv2.warpAffine(f,np.float32([[z0,0,tx],[0,z0,ty]]),(W,HH),flags=cv2.INTER_AREA if z0<1 else cv2.INTER_LINEAR)
        if mb>.004:  # смаз наезда
            a=o.astype(np.float32);n=6
            for j in range(1,n):
                q=1+mb*j/n;a+=cv2.warpAffine(o,np.float32([[q,0,540*(1-q)],[0,q,800*(1-q)]]),(W,HH),borderMode=cv2.BORDER_REPLICATE)
            o=np.clip(a/n,0,255).astype(np.uint8)
        return cv2.LUT(o,s.lut).astype(np.float32)*s.v
def writer(out):
    return subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','1080x1920','-r','30','-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv:flags=accurate_rnd+full_chroma_int+full_chroma_inp+bicubic,format=yuv420p','-c:v','libx264','-preset','fast','-crf','15','-bf','2','-g','30','-threads','1','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-color_range','tv',out],stdin=subprocess.PIPE)
