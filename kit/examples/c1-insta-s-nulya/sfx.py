# звук как в референсе: низкий удар на каждом зуме, затвор на сетке, нарастание перед «первое»
import numpy as np,wave,subprocess
from scipy.signal import butter,sosfiltfilt
from m import *
SR=48000
def rd(f):
    b=subprocess.run(['ffmpeg','-v','error','-i',f,'-ar','48000','-ac','2','-f','f32le','-'],capture_output=True,check=True).stdout;return np.frombuffer(b,np.float32).reshape(-1,2).copy()
D='/tmp/cmp/dm/htdemucs/ref/';nv,vo=rd(D+'no_vocals.wav'),rd(D+'vocals.wav');fl=lambda a,lo=None,hi=None:sosfiltfilt(butter(4,[lo,hi] if lo and hi else (lo or hi),'bandpass' if lo and hi else('highpass' if lo else 'lowpass'),fs=SR,output='sos'),a,axis=0).astype(np.float32)
f2=lambda f:int(f/30*SR)
def fade(a,i=.004,o=.05):
    n=int(i*SR);a[:n]*=np.linspace(0,1,n)[:,None];n=int(o*SR);a[-n:]*=np.linspace(1,0,n)[:,None];return a
# удары: усреднять нельзя (фаза), берём самый чистый — кадр 180 (до подложки)
def cut(a,b,lo,hi,i=.004,o=.06):return fade(fl(nv,lo,hi)[f2(a):f2(b)].copy(),i,o)
BOOM=cut(176.2,191,None,260,.01,.1);SHUT=cut(31,46,900,None,.003,.05);RISE=cut(176,201.3,420,None,.05,.006)
rms=lambda x:20*np.log10(np.sqrt((x**2).mean())+1e-9)
pk=lambda x:abs(x).max()
# уровень голоса автора по громким участкам
def spk(x):
    m=x.mean(1);h=SR//20;e=np.sqrt((m[:len(m)//h*h].reshape(-1,h)**2).mean(1));return np.sqrt((e[e>np.percentile(e,50)]**2).mean())
VR=spk(vo)
if __name__=='__main__':
    print('голос автора',20*np.log10(VR),'удар пик',pk(BOOM),'затвор',pk(SHUT),'нарастание',pk(RISE),'подложка',rms(nv[f2(300):f2(430)]),rms(nv[f2(1100):f2(1220)]))
    for n,x in(('boom',BOOM),('shut',SHUT),('rise',RISE)):
        subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar','48000','-ac','2','-i','-',f'/tmp/cmp/{n}.wav'],input=x.tobytes(),check=True)
    a=fl(nv,None,260)[f2(0):f2(1535)].mean(1);h=f2(1);e=[20*np.log10(abs(a[i*h:(i+1)*h]).max()+1e-6) for i in range(1530)];print([(i,round(e[i])) for i in range(1,1529) if e[i]>-16 and e[i]>=max(e[i-1],e[i+1])])
