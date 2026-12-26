import subprocess,numpy as np,wave
sr=48000
def rd(f,*a):return np.frombuffer(subprocess.run(["ffmpeg","-v","error",*a,"-i",f,"-ac","2","-ar",str(sr),"-f","f32le","-"],capture_output=True).stdout,np.float32).reshape(-1,2)
subprocess.run(["ffmpeg","-v","error","-y","-i","voice.wav","-af","volume=12.7dB,alimiter=limit=0.84:attack=3:release=60:level=false","-ar",str(sr),"voice_n.wav"],check=True)
v=rd("voice_n.wav");m=rd("/home/claude/reels-temp/kit/audio/willix-we-never-made-it.m4a","-ss","8")
n=len(v);print("голос",n/sr,"трек с 8 с",len(m)/sr);assert len(m)>=n
m=m[:n].copy()
def env(x):h=sr//20;k=len(x)//h;return 20*np.log10(np.sqrt((x[:k*h].reshape(k,h,2)**2).mean((1,2)))+1e-9)
ev,em=env(v),env(m);loud=lambda e:np.median(e[e>np.percentile(e,50)])
g=loud(ev)-4.5-np.median(em);m*=1.2*10**(g/20)   # +20% по просьбе Ахмеда
print("голос",loud(ev).round(1),"фон",np.median(env(m)).round(1),"gain",g.round(1))
f=int(1.3*sr);m[-f:]*=np.linspace(1,0,f)[:,None];m[:int(.05*sr)]*=np.linspace(0,1,int(.05*sr))[:,None]
o=v+m;p=np.abs(o).max();print("пик",p.round(2))
with wave.open("premix.wav","wb") as w:w.setnchannels(2);w.setsampwidth(2);w.setframerate(sr);w.writeframes((np.clip(o/max(1,p/.97),-1,1)*32767).astype(np.int16).tobytes())
subprocess.run(["cp","premix.wav","mix.wav"])
