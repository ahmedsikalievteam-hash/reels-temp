# b2 «Признаки низкого интеллекта»: base.mov (нарезка) + заголовок + титры по 1–3 слова. Параметры — style.json (масштаб 720).
import json,subprocess,sys,numpy as np
sys.path.insert(0,"/home/claude/reels-temp/tools")
from sub_miter import render_sub
from PIL import Image
S=1.5; W,H=1080,1920
st=json.load(open("style.json")); ch=json.load(open("chunks.json"))
def layer(kind,lines,bases):
    p=st[kind]
    im,ws=render_sub(p["font"],lines,W,H,size=p["size"]*S,track=p["track"]*S,stroke=p["stroke"]*S,bases=[b*S for b in bases],join=p.get("join","round"),miter=4,SS=3,black=p.get("black",0))
    return im,[w/S for w in ws]
DY=st["dy"]
t1,w1=layer("title",st["title_text"],[b+DY for b in st["title_bases"]])
t2,w2=layer("sub2",[st["sub2_text"]],[st["sub2_base"]+DY]); print("title w",w1,w2)
title=Image.alpha_composite(t1,t2)
subs=[];mx=0
for c in ch:
    L=c["text"].split("\n"); b=[st["cap_base1"]] if len(L)==1 else list(st["cap_bases2"])
    if c.get("hide"): subs.append(np.array(title)); continue
    im,ws=layer("cap",L,b); mx=max(mx,max(ws)); subs.append(np.array(Image.alpha_composite(title,im)))
    if max(ws)>470: print("WIDE",[round(w) for w in ws],c["text"])
print("max sub width",round(mx))
json.dump([{"t":c["t"],"text":c["text"].replace("\n"," ")} for c in ch if not c.get("hide")],open("subs.json","w"),ensure_ascii=False,indent=1)
if "--still" in sys.argv:
    for t in [float(x) for x in sys.argv[sys.argv.index("--still")+1].split(",")]:
        subprocess.run(["ffmpeg","-v","error","-y","-ss",str(t),"-i","base.mov","-frames:v","1","-vf",f"scale={W}:{H}:flags=lanczos","/tmp/_b.png"],check=True)
        k=max(i for i,c in enumerate(ch) if c["t"]<=t+1e-6) if t>=ch[0]["t"] else 0
        fr=Image.open("/tmp/_b.png").convert("RGBA"); fr.alpha_composite(Image.fromarray(subs[k])); fr.convert("RGB").save(f"rf/still_{t}.png")
    sys.exit()
out=sys.argv[1]
dec=subprocess.Popen(["ffmpeg","-v","error","-i","base.mov","-vf",f"scale={W}:{H}:flags=lanczos","-pix_fmt","rgb24","-f","rawvideo","-"],stdout=subprocess.PIPE)
enc=subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r","30","-i","-","-i","base.mov","-map","0:v","-map","1:a","-c:v","libx264","-crf","17","-preset","medium","-pix_fmt","yuv420p","-c:a","aac","-b:a","192k","-movflags","+faststart",out],stdin=subprocess.PIPE)
pre=[(s[...,3:4].astype(np.float32)/255, s[...,:3].astype(np.float32)) for s in subs]
n=0;k=0
while True:
    b=dec.stdout.read(W*H*3)
    if len(b)<W*H*3: break
    t=n/30; n+=1
    while k+1<len(ch) and ch[k+1]["t"]<=t+1e-6: k+=1
    a,c=pre[k]; f=np.frombuffer(b,np.uint8).reshape(H,W,3).astype(np.float32)
    enc.stdin.write((f*(1-a)+c*a).astype(np.uint8).tobytes())
enc.stdin.close(); enc.wait(); print("ok",out,n)
