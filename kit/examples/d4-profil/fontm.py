# подбор гарнитуры: слово референса против каждого шрифта, ширина/трекинг/толщина подгоняются, оценка — совпадение пикселей
import numpy as np,cv2,glob,os,sys
from PIL import Image,ImageDraw,ImageFont
F=np.load('/tmp/ref4.npy',mmap_mode='r');U=4
def crop(f,y0,y1,x0,x1,ch=None,lo=40,hi=235):
    a=np.asarray(F[f])[y0:y1,x0:x1].astype(np.float32);a=a.min(2) if ch is None else a[...,ch];a=np.clip((a-lo)/(hi-lo),0,1);a=cv2.resize(a,None,fx=U,fy=U,interpolation=cv2.INTER_CUBIC);m=a>.5;ys=np.where(m.any(1))[0];xs=np.where(m.any(0))[0];return a[ys[0]:ys[-1]+1,xs[0]:xs[-1]+1]
W={'sub':('свои результаты',crop(350,640,690,180,540)),'sub2':('и как можно',crop(384,640,690,180,540)),'big':('контент',crop(1440,255,350,130,600,2,90,220))}
fs=sorted(set(glob.glob('/home/claude/reels-temp/kit/fonts/*.?tf')+glob.glob('/home/claude/fonts/**/*.?tf',recursive=True)+glob.glob('/usr/share/fonts/**/*.?tf',recursive=True)))
def ren(k,t,tr):
    w=sum(k.getlength(c)+tr for c in t)+80;im=Image.new('L',(int(w)+80,int(k.size*2)),0);d=ImageDraw.Draw(im);x=40
    for c in t:d.text((x,k.size*1.4),c,font=k,fill=255,anchor='ls');x+=k.getlength(c)+tr
    a=np.asarray(im,np.float32)/255;m=a>.5
    if not m.any():return None
    ys=np.where(m.any(1))[0];xs=np.where(m.any(0))[0];return a[ys[0]:ys[-1]+1,xs[0]:xs[-1]+1]
def score(k0,t,R,tune):
    s=100;k=k0(s);a=ren(k,t,0)
    if a is None:return 0,0,0
    s=max(8,round(s*R.shape[0]/a.shape[0]));k=k0(s);b=(0,0,0)
    a0=ren(k,t,0);tr=(R.shape[1]-a0.shape[1])/(len(t)-1);a=ren(k,t,tr);a=cv2.resize(a,(R.shape[1],R.shape[0]));d=1-np.abs(a-R).sum()/(R.sum()+a.sum());return round(float(d),3),round(s/U,1),round(tr/U,2)
if __name__=="__main__":
    O=[]
    for p in fs:
        try:
            k=ImageFont.truetype(p,20);ax=None
            try:ax=k.get_variation_axes()
            except OSError:pass
            if k.getmask('ж').getbbox() is None or bytes(k.getmask('ж'))==bytes(k.getmask('щ')):continue
            vs=[None] if not ax else [v for v in (500,600,650,700,750,800)]
            for v in vs:
                def k0(s,p=p,v=v,ax=ax):
                    f=ImageFont.truetype(p,int(s))
                    if v:f.set_variation_by_axes([(v if (b'eight' in a['name']) else a['default']) for a in ax])
                    return f
                r=[score(k0,t,R,0) for t,R in W.values()];O.append((round(sum(x[0] for x in r)/3,3),os.path.basename(p),v,r))
        except Exception as e:pass
    O.sort(key=lambda x:-x[0])
    for o in O[:14]:print(*o)
