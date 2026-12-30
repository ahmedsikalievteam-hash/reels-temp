# звуки движения: только из brand/zvuki, тише голоса
import subprocess,numpy as np,wave,json,sys
sys.argv=["x"]; from film import G
Z="/home/user/moy-blog/brand/zvuki/"; SR=48000
def ld(f,mx=1.2,sp=1.0,lp=None):
    af=f"asetrate=48000*{sp},aresample=48000"+(f",lowpass=f={lp}" if lp else ""); b=subprocess.run(["ffmpeg","-v","error","-i",Z+f,"-ar","48000","-af",af,"-ac","1","-f","f32le","-"],capture_output=True,check=True).stdout; a=np.frombuffer(b,np.float32).copy(); pk=abs(a).max(); i=np.argmax(abs(a)>pk*.06); a=a[max(0,i-60):i+int(mx*SR)]/pk; n=min(len(a),int(.06*SR)); a[-n:]*=np.linspace(1,0,n); return a
S={"pop":ld("zapsplat_cartoon_bubble_pop_005_40277.mp3",.3),"item":ld("j_pop.mp3",.5),"click":ld("Granular, Button, Select   (15).mp3",.3),"key":ld("dig_click_07.mp3",.15),"whoosh":ld("ES_Swooshes, Whoosh, Softs - Epidemic Sound.mp3",1.1),"swipe":ld("ES_Swooshes, Swish, Fly Swat, Plastic, Swipe In Air - Epidemic Sound.mp3",.25),"ok":ld("ES_User Interface, Click, UI Buttons, Confirm, Option - Epidemic Sound.mp3",.8),"thud":ld("ES_Objects, Household, Clothes Peg, Plastic, Click, Close 03 - Epidemic Sound.mp3",.3,.6,2500)}
EV=[]; add=lambda k,v,*ts:EV.extend((t,k,v) for t in ts)
add("whoosh",.5,.0,7.4,16.5,18.95,28.6,39.3,50.6,75.3,83.1,87.9,93.4,99.4,108.9,117.35,120.05,132.3)
add("item",.55,.3,12.55,13.7,14.5,20.35,24.1,30.1,30.95,32.8,40.35,40.75,41.55,42.3,42.75,43.3,43.6,43.9,62.75,66.6,67.3,68.0,80.75,84.75,85.75,86.8,114.15,120.5,123.7,126.8,138.3)
add("click",.5,11.1,27.0,30.55,31.35,34.8,67.0,67.7,68.4,82.6,106.35,107.8,116.2,140.5)
add("thud",.9,9.4,48.3,112.98,131.47); add("ok",.55,122.95,125.6,128.9,137.65,142.05); add("swipe",.6,101.75,102.3,102.8,104.6,105.75,107.2)
add("key",.5,*[136.5+.107*(i+1) for i in range(7)]); add("click",.35,*[91.45+.12*j for j in range(5)])
for i,(t0,x,y,k,c) in enumerate(G): EV.append((t0+.42+.55*(.6+.4*abs(542-x)/400),"pop",.42 if i<3 else .30))
w=wave.open("mix0.wav"); n=w.getnframes(); m=np.frombuffer(w.readframes(n),np.int16).reshape(-1,2).astype(np.float32)/32768; o=np.zeros(n+SR*2,np.float32); rng=np.random.default_rng(3)
CA,CB=66.02,66.27; back=lambda t: t if t<CA else max(CA,t-(CB-CA))
for t,k,v in EV:
    t=back(t)
    a=S[k]; 
    if k=="pop": r=rng.uniform(.88,1.14); a=np.interp(np.arange(0,len(a)-1,r),np.arange(len(a)),a)
    i=int(max(0,t)*SR); o[i:i+len(a)]+=a*v*.22
o=o[:n,None]; y=m+o; p=abs(y).max(); y*=min(1,.89/p); f=int(.5*SR)
with wave.open("mix.wav","wb") as q: q.setnchannels(2); q.setsampwidth(2); q.setframerate(SR); q.writeframes((y*32767).astype(np.int16).tobytes())
rms=lambda z:20*np.log10(np.sqrt((z**2).mean())+1e-9); print("событий",len(EV),"звуки пик",round(20*np.log10(abs(o).max()),1),"дБ; смесь пик",round(20*np.log10(abs(y).max()),1))
