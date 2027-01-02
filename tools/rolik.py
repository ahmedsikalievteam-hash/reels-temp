#!/usr/bin/env python3
# Паспорт ролика: где остановились и что делать дальше. Живёт на диске и в репозитории, поэтому не теряется при сжатии памяти, новом чате и обрыве.
#   rolik.py                                         — все незаконченные ролики и следующий шаг. Запускать первым делом в любом чате и после любого перерыва
#   rolik.py start ПАПКА реф.mp4 исходник "Название" [номер чата]   — проверка качества исходника и разбор референса
#   rolik.py ok ПАПКА "слова Ахмеда"                 — он одобрил лист «автор и мы» (нужны zamery.json и list*.jpg)
#   rolik.py pravka ПАПКА "слова Ахмеда"             — записать его правку дословно;   rolik.py sdelano ПАПКА номер "что сделал"
#   rolik.py gotovo ПАПКА готовый.mp4 [redaktor.json] — ворота. Только после «МОЖНО» файл можно отправить
#   rolik.py utverdil ПАПКА "слова Ахмеда"           — закрыть ролик;   rolik.py stop ПАПКА "почему" — отложить
import sys,os,json,glob,hashlib,subprocess,datetime,re
H=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));RAB=H+"/kit/v-rabote";now=lambda:datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=4))).strftime("%d.%m.%Y %H:%M")
def md5(f):
    h=hashlib.md5()
    with open(f,"rb") as q:
        for b in iter(lambda:q.read(1<<22),b""):h.update(b)
    return h.hexdigest()
def load(d):
    p=os.path.join(d,"pasport.json")
    if not os.path.exists(p):sys.exit(f"нет паспорта в {d}: сначала rolik.py start")
    return json.load(open(p))
def save(d,P):
    P["izmenen"]=now();P["papka"]=os.path.abspath(d);P["dalshe"]=dalshe(d,P);t=json.dumps(P,ensure_ascii=False,indent=1);open(os.path.join(d,"pasport.json"),"w").write(t)
    os.makedirs(RAB,exist_ok=True);f=f'{RAB}/{P["id"]}.json';open(f,"w").write(t)
    g=lambda *a:subprocess.run(["git","-c","user.name=bot","-c","user.email=bot@local",*a],cwd=H,capture_output=True,text=True,timeout=60)
    try:  # в общий репозиторий — чтобы следующий чат знал; не вышло — не мешаем работе
        g("add",f);g("commit","-qm",f'паспорт {P["id"]}: {P["etap"]}',"--",f);g("fetch","-q","origin","main")
        if g("rebase","-q","--autostash","origin/main").returncode:g("rebase","--abort")
        elif g("push","-q","origin","HEAD:main").returncode:print("(паспорт пока только здесь, в репозиторий не ушёл)")
    except Exception:print("(паспорт пока только здесь)")
def zamery(d):
    B=[];p=d+"/zamery.json"
    try:z=json.load(open(p))
    except Exception as e:return [f"нет zamery.json ({type(e).__name__}): образец — kit/zamery-obrazec.json"]
    if not z.get("shrift"):B.append("zamery.json: не измерен шрифт")
    for s in z.get("shrift",[]):
        try:
            a,b=float(s["vysota_avtor"]),float(s["vysota_nash"])
            w=[float(s.get(k) or 0) for k in("shirina_avtor","shirina_nash")]  # русская строка длиннее: можно ниже буквы, если строка той же ширины
            if abs(a-b)>.04*a+1 and not(w[0] and b<a and abs(w[0]-w[1])<=.04*w[0]) and not s.get("slova_ahmeda"):B.append(f'шрифт «{s.get("gde","")}»: высота букв {b} против {a} у автора')
        except Exception:B.append(f'шрифт «{s.get("gde","")}»: нет высоты букв в пикселях')
        if not s.get("kartinka") or not os.path.exists(os.path.join(d,s["kartinka"])):B.append(f'шрифт «{s.get("gde","")}»: нет картинки «слово автора / наше слово»')
    for k,n in(("smayliki","смайлики"),("svet","свет"),("krupnost","крупность по сценам"),("zvuki","звуки и кадры"),("materialy","откуда каждая картинка")):
        if not z.get(k):B.append(f"zamery.json: пусто «{n}» (нет у автора — так и написать)")
    for m in z.get("materialy",[]) if isinstance(z.get("materialy"),list) else []:
        if not m.get("otkuda"):B.append(f'материал «{m.get("chto")}»: не сказано откуда')
        elif re.search("нарис|сгенер|сток",m["otkuda"],re.I) and not m.get("slova_ahmeda"):B.append(f'материал «{m.get("chto")}»: {m["otkuda"]} — без слов Ахмеда нельзя')
    if z.get("ot_sebya"):B.append("добавлено от себя: "+", ".join(map(str,z["ot_sebya"])))
    return B
def dalshe(d,P):
    if P["etap"] in("утверждён","отложен"):return "ничего"
    if not os.path.isdir(d):return "папки нет (контейнер новый): заново скачать исходник и референс, код — kit/examples или спросить, что утверждено по паспорту"
    o=[x for x in P["pravki"] if not x.get("sdelano")]
    if o:return "сделать правки Ахмеда: "+"; ".join(f'{x["n"]}) «{x["slova"]}»' for x in o)
    if not glob.glob(d+"/razbor/list_*.jpg"):return "tools/razbor.py: открыть ВСЕ листы"
    if not os.path.exists(d+"/razbor/plan.md"):return "написать razbor/plan.md: таблица по каждой сцене автора"
    z=zamery(d)
    if z:return "замеры: "+"; ".join(z[:4])
    if not P.get("ok"):return "лист «автор и мы» (4–6 пар) → Ахмеду → rolik.py ok. До «ок» ролик не собирать"
    if not P.get("dopusk"):return "сборка → tools/para.py (14+ пар) → редактор по kit/REDAKTOR.md → rolik.py gotovo"
    return "отправлен Ахмеду, ждём «утверждаю» или правки" 
def main():
    a=sys.argv[1:]
    if not a:
        L={}
        for f in glob.glob(RAB+"/*.json"):
            try:P=json.load(open(f));q=P["papka"]+"/pasport.json";P=json.load(open(q)) if os.path.exists(q) else P;L[P["id"]]=P
            except Exception:pass
        L=[P for P in L.values() if P["etap"] not in("утверждён","отложен")]
        print("НЕЗАКОНЧЕННЫЕ РОЛИКИ:" if L else "Незаконченных роликов нет.")
        for P in sorted(L,key=lambda p:p["izmenen"]):print(f'- «{P["nazvanie"]}» (чат {P["chat"]}, {P["etap"]}, {P["izmenen"]}), папка {P["papka"]}\n  ДАЛЬШЕ: {dalshe(P["papka"],P)}')
        return 0
    k,d=a[0],a[1].rstrip("/")
    if k=="start":
        ref,src,name=a[2:5];chat=a[5] if len(a)>5 else "?";os.makedirs(d,exist_ok=True)
        if subprocess.run([sys.executable,H+"/tools/kachestvo.py",src]).returncode:print("СТОП: исходник сжат. Не монтировать. Попросить страничку «Кому ролик?» или ссылку iCloud.");return 1
        P={"id":re.sub(r"\W+","-",os.path.basename(os.path.abspath(d)))+"-"+str(chat),"nazvanie":name,"chat":str(chat),"ref":os.path.abspath(ref),"ishodnik":os.path.abspath(src),"ishodnik_mb":round(os.path.getsize(src)/1e6),"nachat":now(),"etap":"разбор","pravki":[]}
        if not glob.glob(d+"/razbor/list_*.jpg"):subprocess.run([sys.executable,H+"/tools/razbor.py",ref,d+"/razbor"])
    else:
        P=load(d)
        if k=="ok":
            B=zamery(d)+([] if glob.glob(d+"/[Ll]ist*.jpg") else ["нет листа list*.jpg"])+([] if len(a)>2 and len(a[2])>1 else ["нет слов Ахмеда"])
            if B:print("НЕЛЬЗЯ записать «ок»:\n- "+"\n- ".join(B));return 1
            P["ok"]={"slova":a[2],"kogda":now()};P["etap"]="сборка";open(d+"/list-ok.txt","a").write(f"{now()} Ахмед: «{a[2]}»\n")
        elif k=="pravka":P["pravki"].append({"n":len(P["pravki"])+1,"slova":a[2],"kogda":now()});P.pop("dopusk",None);P["etap"]="правки"
        elif k=="sdelano":next(x for x in P["pravki"] if x["n"]==int(a[2]))["sdelano"]=a[3]
        elif k=="gotovo":
            r=subprocess.run([sys.executable,H+"/tools/sdacha.py",d,*a[2:4]])
            if r.returncode:return 1
            P["dopusk"]={"fayl":os.path.abspath(a[2]),"md5":md5(a[2]),"kogda":now()};P["etap"]="у Ахмеда"
        elif k=="utverdil":P["utverzhden"]={"slova":a[2],"kogda":now()};P["etap"]="утверждён"
        elif k=="stop":P["etap"]="отложен";P["pochemu"]=a[2]
        else:sys.exit("не знаю команду "+k)
    save(d,P);print(f'«{P["nazvanie"]}»: {P["etap"]}\nДАЛЬШЕ: {P["dalshe"]}');return 0
if __name__=="__main__":sys.exit(main())
