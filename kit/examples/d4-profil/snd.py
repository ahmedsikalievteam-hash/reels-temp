import numpy as np,subprocess,wave,sys
sys.argv=['x','none'];import render as R
SR=48000;Z='/home/user/moy-blog/brand/zvuki/'
def rd(p):return np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i",p,"-ac","2","-ar",str(SR),"-f","f32le","-"],capture_output=True,check=True).stdout,np.float32).reshape(-1,2).copy()
m=rd('mix0.wav');n=int(R.N/30*SR);o=np.zeros((n,2),np.float32);o[:len(m)]=m[:n]
S={'w':('ES_Swooshes, Swish, Fly Swat, Plastic, Swipe In Air - Epidemic Sound.mp3',-17),'b':('Boost.mp3',-19),'p':('pop.mp3',-17),'h':('Hard Whoosh.mp3',-19),'c':('bb_click_02.mp3',-20)}
ev=[(R.F_av,'p')]+[(f,'w') for f in(R.F_nm,R.F_l1,R.F_l2,R.F_l3)]+[(f,'b') for f in(R.F20,R.F40,R.F60,R.F80)]+[(f,'p') for f in(R.H1,R.H2,R.H3)]+[(f,'c') for f in R.GC]+[(f,'c') for f,_ in R.SC[1:]]+[(R.F100,'h'),(R.CARD,'p'),(R.WB,'b')]
for f,k in ev:
    p,db=S[k];a=rd(Z+p);e=np.abs(a).max(1);pk=int(e.argmax());a=a/e.max()*10**(db/20);a=a[max(0,pk-int(.12*SR)):pk+int(.5*SR)];i=int(f/30*SR)-min(pk,int(.12*SR))+int(.03*SR);j=max(0,i);a=a[j-i:];a=a[:n-j];g=min(480,len(a)//3);a[-g:]*=np.linspace(1,0,g)[:,None];o[j:j+len(a)]+=a
o*=min(1,.97/np.abs(o).max())
with wave.open('mix.wav','wb') as w:w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes((o*32767).astype(np.int16).tobytes())
print(len(ev),'звуков',n/SR)
