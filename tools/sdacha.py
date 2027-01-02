# Ворота перед отправкой ролика Ахмеду. usage: sdacha.py папка_ролика готовый.mp4 [redaktor.json]    Код 1 = НЕЛЬЗЯ отправлять.
# В папке ролика должны быть: razbor/ (tools/razbor.py + plan.md), pary*.jpg (tools/para.py), redaktor.json
# паспорт и замеры: tools/rolik.py (вызывать через rolik.py gotovo). Пройдено — пропуск в ~/.montazh/dopusk, без него сторож не даст отправить файл
# redaktor.json пишет агент-редактор: {"file_md5": "...", "shodstvo": 10, "kachestvo": 10, "pary": 14, "ostalos": []}
import sys,os,re,json,glob,hashlib,subprocess
d,f=sys.argv[1:3];rj=sys.argv[3] if len(sys.argv)>3 else d+"/redaktor.json";B=[]
j=json.loads(subprocess.run(["ffprobe","-v","error","-show_entries","stream=codec_type,codec_tag_string,width,height,pix_fmt,avg_frame_rate,sample_rate,duration","-of","json",f],capture_output=True,text=True,check=True).stdout)["streams"]
v=next(s for s in j if s["codec_type"]=="video");a=[s for s in j if s["codec_type"]=="audio"]
if (v["width"],v["height"])!=(1080,1920):B.append(f'размер {v["width"]}x{v["height"]}, нужен 1080x1920')
if v["avg_frame_rate"] not in("30/1","30000/1001"):B.append("частота "+v["avg_frame_rate"])
if v["pix_fmt"]!="yuv420p" or v["codec_tag_string"]!="avc1":B.append(f'{v["pix_fmt"]}/{v["codec_tag_string"]}: на айфоне может не открыться, нужно yuv420p/avc1')
if not a:B.append("нет звука")
elif abs(float(a[0]["duration"])-float(v["duration"]))>.15:B.append("звук и картинка разной длины")
h=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
c=re.search(r"<!-- ФУНДАМЕНТ:НАЧАЛО -->.*?<!-- ФУНДАМЕНТ:КОНЕЦ -->",open(h+"/CLAUDE.md").read(),re.S)
if not c or hashlib.sha256(c[0].encode()).hexdigest()!=open(h+"/kit/fundament.sha").read().strip():B.append("фундамент в CLAUDE.md изменён или стёрт: вернуть из kit/FUNDAMENT.md; менять можно только после слов Ахмеда «меняем фундамент»")
if not os.path.exists(d+"/list-ok.txt"):B.append("нет «ок» Ахмеда на лист «автор и мы»: записать его слова и время в list-ok.txt")
b=open(f,"rb").read()
if b.find(b"moov")>b.find(b"mdat"):B.append("нет faststart")
m=re.search(rb"crf=([\d.]+)",b)
if not m:B.append("не видно настроек сжатия x264 (crf)")
elif float(m[1])>16:B.append(f"сжато: crf {float(m[1])}, нужно не выше 16")
if not glob.glob(d+"/razbor/list_*.jpg"):B.append("референс не разобран: tools/razbor.py")
p=d+"/razbor/plan.md"
if not os.path.exists(p) or os.path.getsize(p)<1500:B.append("нет плана по сценам автора: razbor/plan.md")
if not glob.glob(d+"/pary*.jpg"):B.append("нет пар «референс | наш»: tools/para.py")
try:
    r=json.load(open(rj))
    if r["file_md5"]!=hashlib.md5(b).hexdigest():B.append("редактор смотрел другую версию файла")
    if r["pary"]<14:B.append(f'редактор сверил {r["pary"]} пар, нужно от 14')
    if min(r["shodstvo"],r["kachestvo"])<10:B.append(f'редактор: сходство {r["shodstvo"]}, качество {r["kachestvo"]}; осталось: '+"; ".join(r.get("ostalos",[])))
except (OSError,KeyError,ValueError) as e:B.append(f"нет оценки редактора: redaktor.json ({type(e).__name__})")
# ---- 02.01.2027: паспорт, замеры, претензии, стена и губы — машиной
sys.path.insert(0,h+"/tools");import rolik
try:P=json.load(open(d+"/pasport.json"))
except (OSError,ValueError):P=None;B.append("нет паспорта ролика: tools/rolik.py start (туда же «ок» и правки Ахмеда)")
B+=rolik.zamery(d)
if P:
    if not P.get("ok"):B.append("лист «автор и мы» не одобрен: rolik.py ok")
    B+=[f'не закрыта правка Ахмеда {x["n"]}: «{x["slova"]}» (rolik.py sdelano)' for x in P["pravki"] if not x.get("sdelano")]
try:
    r=json.load(open(rj));o={str(k):str(v) for k,v in r.get("pretenzii",{}).items()};n=re.findall(r"^(\d+)\. ",open(h+"/kit/PRETENZII.md").read(),re.M)
    no=[k for k in n if len(o.get(k,""))<12]
    if no:B.append("редактор не ответил на претензии Ахмеда (kit/PRETENZII.md): "+", ".join(no))
    B+=[f"претензия {k}: {v}" for k,v in o.items() if re.match(r"\s*(брак|заметно|плохо)",v,re.I)]
    c=json.load(open(d+"/razbor/cuts.json"));S=[(x,y) for x,y in zip(c,c[1:]) if y-x>=15];K=[int(x[0]) for x in r.get("pary_kadry",[])]
    ns=[f"{x}–{y-1}" for x,y in S if not any(x<=q<y for q in K)]
    if len(ns)>.15*len(S):B.append("редактор не сверил сцены автора (pary_kadry), кадры: "+", ".join(ns[:8]))
except (OSError,KeyError,ValueError):pass
if P and not B:  # долгая проверка (1–3 мин) — только когда остальное чисто
    z=json.load(open(d+"/zamery.json"))
    if z.get("fon_ne_proveryat"):print("стена и губы машиной не проверены:",z["fon_ne_proveryat"])
    elif not os.path.exists(P["ishodnik"]):B.append("нет исходника "+P["ishodnik"]+": стену и губы сверить не с чем")
    else:
        q=subprocess.run([sys.executable,h+"/tools/fon.py",P["ishodnik"],f,d+"/fon.json"],capture_output=True,text=True);print("стена и губы —",q.stdout.strip()[-400:] or q.stderr[-300:])
        if q.returncode:B.append("стена и губы: "+(q.stdout.strip()[-400:] or "проверка упала: "+q.stderr[-200:])+". Вырезка или тёмная стена есть у самого автора — написать кадры автора в zamery.json, поле fon_ne_proveryat")
if not B:
    k=os.path.expanduser("~/.montazh/dopusk");os.makedirs(k,exist_ok=True);open(k+"/"+hashlib.md5(b).hexdigest(),"w").write(os.path.abspath(f))
print(("НЕЛЬЗЯ отправлять:\n- "+"\n- ".join(B)) if B else f"МОЖНО: {os.path.getsize(f)/1e6:.0f} МБ, crf {float(m[1])}");sys.exit(bool(B))
