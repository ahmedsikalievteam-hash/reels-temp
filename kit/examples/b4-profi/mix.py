import subprocess,numpy as np,wave
SR=48000; Z="/home/user/moy-blog/brand/zvuki/"
print(subprocess.run(["python3","/home/claude/reels-temp/tools/mix_fon.py","base.wav","fon.wav"],capture_output=True,text=True).stdout.strip())
def L(f): return np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i",f,"-ac","2","-ar",str(SR),"-f","s16le","-"],capture_output=True).stdout,np.int16).reshape(-1,2).astype(np.float64)/32768
def onset(a,mx):   # обрезать тишину в начале, ограничить длину с затуханием
    e=abs(a).max(1); i=max(int(np.argmax(e>e.max()*.2))-int(.004*SR),0); a=a[i:i+int(mx*SR)].copy(); f=min(int(.04*SR),len(a)); a[-f:]*=np.linspace(1,0,f)[:,None]; return a/abs(a).max()
x=L("fon.wav").copy()
clk=onset(L(Z+"ES_Objects, Household, Clothes Peg, Plastic, Click, Close 03 - Epidemic Sound.mp3"),.12); sh=onset(L(Z+"Shutter 1.mp3"),.45)
t=np.arange(int(.22*SR))/SR; boom=(np.sin(2*np.pi*(62*t-60*t*t))*np.exp(-t/.055))[:,None].repeat(2,1); boom[:96]*=np.linspace(0,1,96)[:,None]
def put(s,t,g):
    i=int(t*SR); x[i:i+len(s)]+=s[:max(len(x)-i,0)]*g
for q in (7.03,17.77,37.32,43.20): put(sh,q-.03,.22); put(boom,q-.02,.30)
for q in (4.33,12.80,13.66,14.74,18.42,22.95,27.60,32.18,33.65,34.39,34.79,42.75,45.934): put(clk,q,.20)
for q in (9.2,19.30,25.72,32.90): put(clk,q,.09)
p=abs(x).max(); x*=min(1,.97/p); print("пик",round(p,2))
with wave.open("mix.wav","wb") as w: w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes((x*32767).astype(np.int16).tobytes())
