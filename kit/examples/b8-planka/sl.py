# скользящие окна: несколько длин и скоростей; калибровка на v1.7 (там был обрывок «но при»)
import sys,json,subprocess,numpy as np,wave
sys.path.insert(0,"/home/claude/shims")
import torch,gigaam
torch.set_num_threads(4);m=gigaam.load_model("v3_rnnt")
def L(p,sp=1.0):return np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i",p,"-ac","1","-af",f"atempo={sp}","-ar","16000","-f","s16le","-"],capture_output=True).stdout,np.int16)
def T(x):
    x=np.concatenate([np.zeros(2400,np.int16),x,np.zeros(2400,np.int16)])
    with wave.open("_s.wav","wb") as f:f.setnchannels(1);f.setsampwidth(2);f.setframerate(16000);f.writeframes(x.tobytes())
    r=m.transcribe("_s.wav");return r.text if hasattr(r,"text") else r
p,t0,t1=sys.argv[1],float(sys.argv[2]),float(sys.argv[3])
for sp in(1.0,.7):
    A=L(p,sp)
    for W in(.6,.8,1.4):
        o=[];t=t0
        while t<t1:o.append(f"{t:.2f}:{T(A[int(t/sp*16000):int((t+W)/sp*16000)])}");t+=.15
        print(sp,W,' | '.join(o),flush=True)
