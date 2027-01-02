import json,subprocess,wave,numpy as np
# правка плана: перед «а если ты так думаешь» пауза комнатным тоном (в исходнике слова впритык)
K=json.load(open("cuts.json"))["frames"]; SR=48000
a=np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i","src.mp4","-ac","2","-ar",str(SR),"-f","s16le","-"],capture_output=True).stdout,np.int16).reshape(-1,2).astype(np.float32)
room=a[int(110.12*SR):int(110.36*SR)]; print("room dB",20*np.log10(np.sqrt((room**2).mean())/32768+1e-9))
parts=[];sel=[];MUTE=json.load(open("mute.json"))
for f0,f1 in K:
    x=a[f0*1600:f1*1600].copy(); f=int(.010*SR); r=np.linspace(0,1,f)[:,None]
    for m0,m1 in MUTE:
        s0=max(int(m0*SR)-f0*1600,0); s1=min(int(m1*SR)-f0*1600,len(x))
        if s1>s0:
            rr=np.resize(room,(s1-s0,2)).copy(); n=min(f,(s1-s0)//2); w=np.ones(s1-s0)[:,None]
            if s0>0: w[:n]=np.linspace(0,1,n)[:,None]
            if s1<len(x): w[-n:]=np.linspace(1,0,n)[:,None]
            x[s0:s1]=x[s0:s1]*(1-w)+rr*w
    x[:f]*=r; fe=int(.035*SR) if f1==2838 else f; x[-fe:]*=np.linspace(1,0,fe)[:,None]; parts.append(x); sel.append((f0,f1))
au=np.concatenate(parts).clip(-32768,32767).astype(np.int16)
with wave.open("base.wav","wb") as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(au.tobytes())
expr="+".join(f"between(n,{x},{y-1})" for x,y in sel)
subprocess.run(["ffmpeg","-v","error","-y","-i","src.mp4","-vf",f"select='{expr}',setpts=N/30/TB","-an","-r","30","-c:v","libx264","-crf","12","-preset","veryfast","-pix_fmt","yuv420p","base.mp4"],check=True)
print("кадров",sum(y-x for x,y in sel),"звук",len(au)/SR)
