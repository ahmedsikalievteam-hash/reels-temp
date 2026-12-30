import json,subprocess,numpy as np,wave
S=json.load(open('cuts.json'));sr=48000
a=np.frombuffer(subprocess.run(f"ffmpeg -v error -i src.mp4 -ac 1 -ar {sr} -f s16le -".split(),capture_output=True).stdout,np.int16).astype(np.float32)
f=int(.012*sr);o=[]
for x,y in S:
    i=x*1600;j=y*1600;g=a[i:j].copy()
    if len(g)<j-i:g=np.pad(g,(0,j-i-len(g)))
    r=np.linspace(0,1,f);g[:f]*=r;g[-f:]*=r[::-1];o.append(g)
o=np.concatenate(o)
# ПРИЗВУК «о-» перед «возможности»: заменить фоном комнаты из соседней паузы
x0,x1=int(14.06*sr),int(14.18*sr);k=int(.01*sr);p=int(9.80*sr);t=o[p:p+x1-x0].copy();w=np.ones(x1-x0);w[:k]=np.linspace(0,1,k);w[-k:]=np.linspace(1,0,k);o[x0:x1]=o[x0:x1]*(1-w)+t*w
with wave.open('voice.wav','wb') as w:w.setnchannels(1);w.setsampwidth(2);w.setframerate(sr);w.writeframes(o.astype(np.int16).tobytes())
print(len(o)/sr)
