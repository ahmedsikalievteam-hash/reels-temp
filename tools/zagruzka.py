# Видео, которые Ахмед загрузил своей страничкой (полное качество).
# У каждого монтажёра свой номер (1–5, как в названии чата). Чужое не брать.
# usage: zagruzka.py                       — кто чем занят и что лежит
#        zagruzka.py НОМЕР ПАПКА           — забрать СВОЙ ролик: ПАПКА/orig.<ext> (видео Ахмеда) и ПАПКА/ref.<ext> (ролик автора); на странице встанет «Монтирует»
#        zagruzka.py НОМЕР ПАПКА ещё       — скачать ещё раз ролик, который уже в работе (сорвалось или пропала папка)
#        zagruzka.py НОМЕР имя "Название"  — подписать ролик на странице (сразу, как понял тему)
#        zagruzka.py НОМЕР занят "Название" — делаешь ролик, который пришёл не через страничку
#        zagruzka.py НОМЕР готово          — отправил ролик Ахмеду: на странице «Готово, посмотри в чате»
#        zagruzka.py НОМЕР утвердил        — Ахмед сказал «утверждаю»: монтажёр снова «Свободен»
# Лежат 3 дня. Страница и хранилище: репозиторий moy-blog, sites/zagruzka/README.md. Адрес страницы секретный: в файлы и чужие тексты не писать.
import sys,json,os,subprocess,urllib.request,time
from concurrent.futures import ThreadPoolExecutor
A="b910402ece62a0ae5bad8285e08282b5"; C=7600000
def g(u,t=120):
    for a in range(6):
        try: return urllib.request.urlopen(urllib.request.Request(u,headers={"User-Agent":"montazh"}),timeout=t).read()
        except Exception:
            if a==5: raise
            time.sleep(2**a)
code=next(x["text"] for x in json.loads(g(f"https://api.cloudflare.com/client/v4/accounts/{A}/workers/scripts/zagruzka/settings"))["result"]["bindings"] if x["name"]=="CODE")
B=f"https://zagruzka.ahmedsikalievteam.workers.dev/{code}/"
def post(a,d): return json.loads(urllib.request.urlopen(urllib.request.Request(B+a,data=json.dumps(d).encode(),method="POST",headers={"User-Agent":"montazh"}),timeout=60).read())
def vid(x): return "—" if not x else f'{x["w"]}x{x["h"]}, {x["dur"]:.0f} с, {x["size"]/1e6:.0f} МБ'
v=sys.argv[1:]
if not v:
    for x in json.loads(g(B+"board")):
        n=x["next"] or {}; w=x["now"]; print(f'Монтаж {x["m"]}:',({"work":"монтирует","ready":"готово, ждёт Ахмеда"}[w["st"]]+(f' «{w["name"]}»' if w["name"] else "")) if w else "свободен","| новый ролик: видео Ахмеда",vid(n.get("b")),"| автор",vid(n.get("a")) ) if n else print(f'Монтаж {x["m"]}:',({"work":"монтирует","ready":"готово, ждёт Ахмеда"}[w["st"]]+(f' «{w["name"]}»' if w["name"] else "")) if w else "свободен")
    sys.exit()
m=int(v[0]); assert 1<=m<=5 and len(v)>1,"номер монтажёра 1–5 и папка или команда"
if v[1] in ("имя","готово","утвердил","занят"):
    r=post("st",{"m":m,"busy":v[2]} if v[1]=="занят" else {"m":m,"name":v[2]} if v[1]=="имя" else {"m":m,"st":"ready" if v[1]=="готово" else "done"}); print("ок" if r.get("ok") else "у тебя сейчас нет ролика в работе"); sys.exit()
d=v[1]; os.makedirs(d,exist_ok=True); assert not [f for f in os.listdir(d) if f.startswith(("orig.","ref."))],"в папке уже есть orig или ref: возьми новую папку"
def get(x,nm):
    f=os.path.join(d,nm+(os.path.splitext(x["name"])[1].lower() or ".mov")); n=-(-x["size"]//C)
    with open(f+".part","wb") as o, ThreadPoolExecutor(6) as e:
        for s in range(0,n,24):
            for b in e.map(lambda i:g(f'{B}part/{x["id"]}/{i}'),range(s,min(n,s+24))): o.write(b)
    assert os.path.getsize(f+".part")==x["size"],"размер не сошёлся"; os.rename(f+".part",f); print(f,x["size"],vid(x)); return f
r=post("take",{"m":m,"again":int(v[-1]=="ещё")})
if r.get("none"): sys.exit(f"Монтаж {m}: нового ролика нет. Спроси у Ахмеда, тому ли монтажёру он загрузил (список: zagruzka.py)")
if r.get("wait"): sys.exit("видео ещё грузится")
if r["a"]: get(r["a"],"ref")
else: print("ролика автора нет: уточни у Ахмеда, с чего делать")
f=get(r["b"],"orig"); subprocess.run(["python3",os.path.join(os.path.dirname(os.path.abspath(__file__)),"kachestvo.py"),f])
