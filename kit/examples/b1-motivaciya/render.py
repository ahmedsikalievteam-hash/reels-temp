import json,subprocess,sys,numpy as np
from PIL import Image,ImageDraw,ImageFont
from sub_miter import render_sub
W=json.load(open("words.json")); env=np.load("env.npy"); fl=np.percentile(env,10)
A,B=1.20,40.30; S=1.5; SS=4   # масштаб 720→1080, суперсэмплинг
texts=["тебе не нужна мотивация","тебе нужен самоконтроль","тебе не нужно больше времени","тебе нужно меньше отвлекаться","тебе не нужна сильная воля","тебе нужно просто понять,\nчего ты вообще хочешь","тебе не нужно занижать цели","тебе нужны просто\nлюди вокруг получше","тебе не нужно больше действий","тебе нужно просто благодарить\nГоспода за то, что у тебя есть"]
starts=[i for i,w in enumerate(W) if w["w"]=="тебе"]
f=ImageFont.truetype("/home/claude/fonts/arimo400.ttf",int(32*S*SS))
TR=1.5*S*SS; ST=round(2.2*S*SS); STEP=44*S*SS
def line(d,cy_base,t):
    xs=[];x=0
    for ch in t: xs.append(x); x+=f.getlength(ch)+TR
    Wd=x-TR; x0=1080*SS/2-Wd/2
    for ch,xx in zip(t,xs): d.text((x0+xx,cy_base),ch,font=f,fill="white",anchor="ls",stroke_width=ST,stroke_fill="black")
    return Wd/SS/S
subs=[]
for n,(i,t) in enumerate(zip(starts,texts)):
    k=int((W[i]["s"]-0.25)*100)
    while env[k]<fl+14: k+=1
    on=W[i]["s"]+min(max(k/100-W[i]["s"],0),0.10)
    subs.append({"t":round(max(0,on-A),3) if n else 0.0,"text":t.replace("\n"," ")})
    L=t.split("\n"); bases=[975.9] if len(L)==1 else [942.9,1008.9]
    im,wd=render_sub("/home/claude/fonts/nimbus-sans400.otf",L,1080,1920,size=48,track=2.25,stroke=5.0,bases=bases,join='miter',miter=4,SS=4,black=22)
    print([round(w/1.5) for w in wd],t.replace("\n"," / ")); im.save(f"sub{n}.png")
json.dump(subs,open("subs.json","w"),ensure_ascii=False,indent=1)
if "--png" in sys.argv: sys.exit()
D=B-A; cmd=["ffmpeg","-v","error","-y","-ss",str(A),"-t",str(D),"-i","src.mp4"]
for n in range(len(subs)): cmd+=["-i",f"sub{n}.png"]
fc="[0:v]fps=30,scale=1080:1920:flags=lanczos[v0];"
for n,s in enumerate(subs):
    e=subs[n+1]["t"] if n+1<len(subs) else D+1
    fc+=f"[v{n}][{n+1}:v]overlay=enable='gte(t,{s['t']})*lt(t,{e})'[v{n+1}];"
fc+="[0:a]volume=10dB[a]"
out=sys.argv[1] if len(sys.argv)>1 else "b1_v1.1.mp4"
cmd+=["-filter_complex",fc,"-map",f"[v{len(subs)}]","-map","[a]","-c:v","libx264","-crf","17","-preset","medium","-pix_fmt","yuv420p","-c:a","aac","-b:a","192k","-movflags","+faststart",out]
subprocess.run(cmd,check=True); print("ok",out)
