import subprocess,numpy as np,wave
from render import ROWS
SR=48000
print(subprocess.run(["python3","/home/claude/reels-temp/tools/mix_fon.py","base.wav","fon.wav"],capture_output=True,text=True).stdout)
L=lambda f:np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i",f,"-ac","2","-ar",str(SR),"-f","s16le","-"],capture_output=True).stdout,np.int16).reshape(-1,2).astype(np.float64)/32768
x=L("fon.wav").copy(); c=L("/home/user/moy-blog/brand/zvuki/mouse_click_06.mp3"); c=c*(.18/abs(c).max())
for r in ROWS:
    for t in (r[1],r[3]):
        i=int((t+.05)*SR); x[i:i+len(c)]+=c[:len(x)-i]
p=abs(x).max(); x*=min(1,.97/p); print("пик",round(p,2))
with wave.open("mix.wav","wb") as w: w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes((x*32767).astype(np.int16).tobytes())
