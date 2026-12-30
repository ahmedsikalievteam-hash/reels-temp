# «Редактор»: проверка готового ролика до отправки Ахмеду.
# usage: editor_check.py final.mp4 [caption_text]
# 1) дословная расшифровка GigaAM v3 итогового звука
# 2) дубли/заходы: повтор 2+ слов подряд в пределах 8 с, одно слово дважды подряд, огрызки
# 3) «э/м/а»-паразиты
# 4) обрезанные концовки: громкость падает с голоса в тишину быстрее 20 мс
import sys, json, subprocess, re, numpy as np, os
args=[x for x in sys.argv[1:] if not x.startswith("--subs=")]
subs=[x[7:] for x in sys.argv[1:] if x.startswith("--subs=")]
src=args[0]; cap=args[1] if len(args)>1 else ""
wj="/tmp/_ec_words.json"
subprocess.run([sys.executable,"/home/claude/tools/gtrans.py",src,wj,"v3_rnnt"],capture_output=True)
W=json.load(open(wj)); t=[re.sub(r"[^\wё-]","",x["w"].lower()) for x in W]
print("ТЕКСТ:", " ".join(x["w"] for x in W)); flags=[]
FILL={"э","ээ","эээ","м","мм","ммм","а-а","эм","ам"}
for i,x in enumerate(t):
    if x in FILL: flags.append((W[i]["s"],"паразит «%s»"%x))
    if i and x==t[i-1] and len(x)>2: flags.append((W[i]["s"],"слово дважды «%s»"%x))
for n in (4,3,2):
    for i in range(len(t)-n):
        g=t[i:i+n]
        if sum(len(z) for z in g)<7: continue
        for j in range(i+1,len(t)-n+1):
            if W[j]["s"]-W[i]["s"]>(8 if n>2 else 3): break
            if t[j:j+n]==g and j>=i+n-0 and j!=i:
                flags.append((W[j]["s"],"повтор «%s» (было в %.1f)"%(" ".join(g),W[i]["s"])))
# обрезанные концовки: голос ≥30 мс, затем тишина за 10 мс (калибровка: плохая Привычки v1 = 8, v3 = 1, сырые дубли = 0–1)
sr=16000; a=np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i",src,"-ac","1","-ar",str(sr),"-f","s16le","-"],capture_output=True).stdout,np.int16).astype(np.float32)/32768
h=sr//200; n=len(a)//h; env=20*np.log10(np.sqrt((a[:n*h].reshape(n,h)**2).mean(1))+1e-9)
fl=np.percentile(env,10)
for i in range(6,n-3):
    if env[i-6:i].min()>fl+20 and env[i+2]<fl+4 and env[i+3]<fl+4:
        w=[x["w"] for x in W if x["s"]<=i/200+0.05][-1:] 
        flags.append((i/200,"обрыв звука после «%s» — проверить концовку"%(w[0] if w else "?")))
seen=set(); out=[]
for s,m in sorted(flags):
    k=(round(s,0),m.split("«")[0])
    if k in seen: continue
    seen.add(k); out.append((s,m))
for s,m in out: print(f"  {s:6.2f} с — {m}")
if cap:
    sp=" ".join(t)
    for kw in re.findall(r"«([^»]+)»|в (директ|комментари\w*)",cap):
        k=[z for z in kw if z][0].lower()
        if k[:6] not in sp: print("  ПОДПИСЬ: в тексте есть «%s», а в речи нет"%k)
if subs:  # subs.json: [{"t": старт титра в итоговом ролике, "text": "..."}]
    S=json.load(open(subs[0])); d=[]
    for x in S:
        fw=re.sub(r"[^\wё-]","",x["text"].split()[0].lower())
        c=[w["s"] for w,k in zip(W,t) if k==fw and abs(w["s"]-x["t"])<1.0]
        if c: d.append(x["t"]-min(c,key=lambda v:abs(v-x["t"])))
    if d:
        d=np.array(d); print(f"  СИНХРОН титров: медиана {np.median(d):+.2f} с, худший {d[np.argmax(abs(d))]:+.2f} с ({len(d)} титров)")
        if abs(np.median(d))>0.08 or abs(d).max()>0.25: out.append((0,"титры разъехались со звуком"))
print("ИТОГ:", "чисто" if not out else f"{len(out)} мест на проверку")
