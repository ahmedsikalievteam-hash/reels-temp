# Дословная расшифровка GigaAM v3 с таймкодами слов. usage: gtrans.py in.wav out.json
import sys, os, json, subprocess, numpy as np
sys.path.insert(0, "/home/claude/shims")
import torch, gigaam
torch.set_num_threads(2)
src, out = sys.argv[1], sys.argv[2]
sr = 16000
a = np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i",src,"-ac","1","-ar",str(sr),"-f","s16le","-"],capture_output=True).stdout, np.int16).astype(np.float32)/32768
# огибающая 10 мс → режем на куски ≤20 с по самым тихим местам
hop = sr//100; n = len(a)//hop
env = 20*np.log10(np.sqrt((a[:n*hop].reshape(n,hop)**2).mean(1))+1e-9)
cuts=[0]; MAX=2000
while n-cuts[-1] > MAX:
    lo=cuts[-1]+1200; hi=cuts[-1]+MAX
    w=np.convolve(env[lo:hi],np.ones(15)/15,"same"); cuts.append(lo+int(np.argmin(w)))
cuts.append(n)
m = gigaam.load_model(sys.argv[3] if len(sys.argv)>3 else "v3_rnnt")
words=[]; tmp="/tmp/_gchunk_%d.wav"%os.getpid()   # свой файл на процесс: два распознавания сразу путали расшифровки (01.01.2027)
for s,e in zip(cuts[:-1],cuts[1:]):
    seg=(a[s*hop:e*hop]*32767).astype(np.int16)
    import wave
    with wave.open(tmp,"wb") as f: f.setnchannels(1); f.setsampwidth(2); f.setframerate(sr); f.writeframes(seg.tobytes())
    r=m.transcribe(tmp, word_timestamps=True)
    for w in (r.words or []):
        words.append({"w":w.text if hasattr(w,"text") else w.word,"s":round(s/100+w.start,3),"e":round(s/100+w.end,3)})
json.dump(words,open(out,"w"),ensure_ascii=False,indent=0)
print(" ".join(f"[{x['s']:.2f}]{x['w']}" for x in words))
