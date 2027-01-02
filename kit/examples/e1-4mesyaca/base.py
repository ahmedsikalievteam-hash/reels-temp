import json,subprocess,numpy as np,wave
S=json.load(open('cuts.json'));sr=48000
a=np.frombuffer(subprocess.run(f"ffmpeg -v error -i src.mp4 -ac 1 -ar {sr} -f s16le -".split(),capture_output=True).stdout,np.int16).astype(np.float32)
f=int(.012*sr);o=[]
for x,y in S:
    i=round(x*30)*1600;j=round(y*30)*1600;g=a[i:j].copy()
    if len(g)<j-i:g=np.pad(g,(0,j-i-len(g)))
    r=np.linspace(0,1,f);g[:f]*=r;g[-f:]*=r[::-1];o.append(g)
o=np.concatenate(o)
with wave.open('voice.wav','wb') as w:w.setnchannels(1);w.setsampwidth(2);w.setframerate(sr);w.writeframes(o.astype(np.int16).tobytes())
print(len(o)/sr)
