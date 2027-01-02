# Фон под голос — единая громкость для всех монтажных чатов (Ахмед, 24.12.2026). usage: mix_fon.py voice.wav mix.wav
# voice.wav — чистый голос после нарезки, без фона. Голос приводится к −18 LUFS, фон — на 3,5 дБ тише голоса.
import re,subprocess,sys,wave,numpy as np
FON=-3.5      # 24.12: норма −2,1 дБ понижена на 15% по слову Ахмеда (×0,85 = −1,4 дБ). Менять только по его слову
TRACK="/home/claude/reels-temp/kit/audio/willix-we-never-made-it.m4a"; START="8"; SR=48000
src,out=sys.argv[1:3]
r=subprocess.run(["ffmpeg","-hide_banner","-nostats","-i",src,"-af","ebur128=framelog=quiet","-f","null","-"],capture_output=True,text=True).stderr
gain=-18-float(re.findall(r"I:\s+(-?[\d.]+) LUFS",r)[-1])
def rd(f,pre=(),af="anull"):
    b=subprocess.run(["ffmpeg","-v","error",*pre,"-i",f,"-af",af,"-ac","2","-ar",str(SR),"-f","f32le","-"],capture_output=True,check=True).stdout
    return np.frombuffer(b,np.float32).reshape(-1,2)
v=rd(src,af=f"volume={gain:.2f}dB,alimiter=limit=0.84:attack=3:release=60:level=false"); m=rd(TRACK,("-ss",START)); n=len(v)
assert len(m)>=n,"трек короче ролика"
m=m[:n].copy(); h=SR//20
env=lambda x:20*np.log10(np.sqrt((x[:len(x)//h*h].reshape(-1,h*2)**2).mean(1))+1e-9)
e=env(v); loud=np.median(e[e>np.median(e)]); m*=10**((loud+FON-np.median(env(m)))/20)
fm=np.median(env(m)); f=int(1.3*SR); a=int(.05*SR); m[-f:]*=np.linspace(1,0,f)[:,None]; m[:a]*=np.linspace(0,1,a)[:,None]
o=v+m; p=np.abs(o).max(); o*=min(1,.97/p)
with wave.open(out,"wb") as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((o*32767).astype(np.int16).tobytes())
print(f"голос {loud:.1f} дБ (усилен на {gain:.1f}), фон {fm:.1f} дБ, разница {fm-loud:.1f} дБ, пик {p:.2f}, {n/SR:.2f} с")
