# низкие удары — те же, что у автора: вырезаны из дорожки референса без голоса, ниже 260 Гц
import wave,numpy as np,json,subprocess
from scipy.signal import butter,sosfiltfilt
w=wave.open("mix0.wav");m=np.frombuffer(w.readframes(w.getnframes()),np.int16).reshape(-1,2).astype(np.float32)/32767
r=np.frombuffer(subprocess.run("ffmpeg -v error -i dem/htdemucs/ref/no_vocals.wav -ac 2 -ar 48000 -f f32le -".split(),capture_output=True).stdout,np.float32).reshape(-1,2)
so=butter(4,260,"low",fs=48000,output="sos");r=sosfiltfilt(so,r,axis=0).astype(np.float32);env=np.abs(r).max(1)
T=json.load(open("boom.json"));SRC=((2.30,1.25),(28.62,1.75),(38.98,1.2),(47.42,1.6))
for t,(a,d) in zip(T,SRC):
    i=int(a*48000);b=r[i:i+int(d*48000)].copy();e=np.abs(b).max(1);o=int(np.argmax(e>.12*e.max()));b=b[max(0,o-240):];n=len(b);f=int(.3*48000);b[-f:]*=np.linspace(1,0,f)[:,None]**1.5;b[:240]*=np.linspace(0,1,240)[:,None]
    g=.38/np.abs(b).max();s=int(t*48000);q=b[:len(m)-s]*g;m[s:s+len(q)]+=q;h=4800;print(round(t,2),"с начала",round(o/48000,2),"огиб.",[round(float(20*np.log10(np.sqrt((q[k:k+h]**2).mean())+1e-6))) for k in range(0,len(q)-h,h)])
pk=np.abs(m).max();m*=min(1,.93/pk);print("пик",pk)
o=wave.open("mix.wav","wb");o.setnchannels(2);o.setsampwidth(2);o.setframerate(48000);o.writeframes((m*32767).astype(np.int16).tobytes());o.close()
