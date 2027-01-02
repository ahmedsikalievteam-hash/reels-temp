# звуки поверх сведения: только brand/zvuki, тише голоса
import subprocess,numpy as np,wave,json
Z="/home/user/moy-blog/brand/zvuki/"; SR=48000
import sys; sys.argv=["x"]
from render import ws
t=lambda i:ws(i)/30
def ld(f,mx=1.2,sp=1.0):
    b=subprocess.run(["ffmpeg","-v","error","-i",Z+f,"-ar","48000","-af",f"asetrate=48000*{sp},aresample=48000","-ac","1","-f","f32le","-"],capture_output=True,check=True).stdout; a=np.frombuffer(b,np.float32).copy(); pk=abs(a).max(); i=np.argmax(abs(a)>pk*.06); a=a[max(0,i-60):i+int(mx*SR)]/pk; n=min(len(a),int(.06*SR)); a[-n:]*=np.linspace(1,0,n); return a
S={"wh":ld("ES_Swooshes, Whoosh, Softs - Epidemic Sound.mp3",1.0),"sw":ld("ES_Swooshes, Swish, Fly Swat, Plastic, Swipe In Air - Epidemic Sound.mp3",.25),"ck":ld("Granular, Button, Select   (15).mp3",.3),"key":ld("dig_click_07.mp3",.15),"pop":ld("j_pop.mp3",.5),"hit":ld("ES_Objects, Household, Clothes Peg, Plastic, Click, Close 03 - Epidemic Sound.mp3",.4,.7),"ok":ld("ES_User Interface, Click, UI Buttons, Confirm, Option - Epidemic Sound.mp3",.8)}
EV=[(t(3)-.1,"wh",.8),(t(4),"sw",.6),(t(7),"ck",.7),(t(8),"ck",.7),(t(9),"ck",.7),(t(13),"hit",.9),(t(28),"hit",.7),(t(29)-.15,"wh",.8),(t(38),"hit",.9),(t(41)-.08,"sw",.5),(t(70)-.05,"sw",.7),(t(73)-.05,"sw",.5),(t(101)-.05,"sw",.6),(t(128),"hit",.8),(t(130)-.05,"wh",.8),(t(139),"ck",.9),(t(146),"ck",.9),(t(167),"hit",.9),(t(202),"pop",.6),(t(204),"pop",.6),(t(206),"pop",.6),(t(207),"pop",.75),(t(218),"sw",.5)]+[(t(219)+k*.0667,"key",.7) for k in range(4)]+[(t(219)+.42,"ok",.6)]
w=wave.open("mix0.wav"); n=w.getnframes(); m=np.frombuffer(w.readframes(n),np.int16).reshape(-1,2).astype(np.float32)/32768; o=np.zeros(n+SR*2,np.float32)
for s,k,v in EV: a=S[k]; i=int(max(0,s)*SR); o[i:i+len(a)]+=a*v*.24
o=o[:n,None]; y=m+o; p=abs(y).max(); y*=min(1,.89/p)
with wave.open("mix.wav","wb") as q: q.setnchannels(2); q.setsampwidth(2); q.setframerate(SR); q.writeframes((y*32767).astype(np.int16).tobytes())
print("событий",len(EV),"пик звуков",round(20*np.log10(abs(o).max()),1),"пик смеси",round(20*np.log10(abs(y).max()),1))
