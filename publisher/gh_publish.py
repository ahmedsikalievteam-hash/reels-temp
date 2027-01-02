"""Публикатор пробных рилсов @sikalievv на GitHub Actions, без Claude (30.12.2026, Ахмед: «Ну окей, давай»).
Работает, только если в publisher/GLAVNYI.txt стоит github. DRY=1 — холостой прогон: выбирает и собирает ролик, но не публикует и очередь не меняет.
Выбор ролика — publisher/pick.py (правила Ахмеда не дублируются), копии — uniq2.py, исходники — ветка inbox."""
import json, os, re, subprocess, sys, time, urllib.error, urllib.parse, urllib.request
from datetime import datetime, timedelta, timezone

DRY = os.environ.get("DRY") == "1"
T, UID = os.environ.get("IG_TOKEN", "").strip(), "17841400061433029"
G = "https://graph.facebook.com/v21.0"
Q, P = "publisher/queue.json", "/home/claude/pub"
YER = timezone(timedelta(hours=4))
SLOVO = re.compile("КЛИЕНТЫ|БЛОГ|КАРТА|РАЗБОР|ГАЗ")
GIT = ["git", "-c", "user.name=publisher", "-c", "user.email=publisher@local"]

def sh(*a, **k): return subprocess.run(a, check=True, capture_output=True, **k).stdout
def note(s): print(f"::notice::{s}")
def issue(title, body):
    if DRY: return print("ISSUE", title, body)
    try:
        if title in sh("gh", "issue", "list", "--state", "open", "--limit", "50", "--json", "title").decode(): return
        sh("gh", "issue", "create", "--title", title, "--body", body)
    except Exception as e: print("issue:", e)

def api(method, url, data=None, headers=None, body=None):
    if data is not None: body = urllib.parse.urlencode(data).encode()
    r = urllib.request.Request(url, data=body, method=method, headers=headers or {"Authorization": f"Bearer {T}"})
    try:
        with urllib.request.urlopen(r, timeout=600) as f: return json.loads(f.read() or b"{}")
    except urllib.error.HTTPError as e: raise RuntimeError(f"{e.code} {url.split('?')[0]}: {e.read().decode()[:600]}")

def posledniy(): return api("GET", f"{G}/{UID}/media?fields=permalink,timestamp,caption&limit=1")["data"][0]

def host(path):
    if os.path.getsize(path) > 90_000_000:   # лимит GitHub 100 МБ
        sh("ffmpeg", "-v", "error", "-y", "-i", path, "-c:v", "libx264", "-preset", "medium", "-crf", "21", "-maxrate", "6M", "-bufsize", "12M",
           "-pix_fmt", "yuv420p", "-c:a", "copy", "-movflags", "+faststart", "/tmp/small.mp4"); path = "/tmp/small.mp4"
    blob = sh("git", "hash-object", "-w", path).decode().strip()
    tree = sh("git", "mktree", input=f"100644 blob {blob}\tv.mp4\n".encode()).decode().strip()
    c = sh(*GIT, "commit-tree", tree, "-m", "tmp").decode().strip()
    sh("git", "push", "-q", "-f", "origin", f"{c}:refs/heads/gh-tmp")
    return f"https://raw.githubusercontent.com/{os.environ['GITHUB_REPOSITORY']}/{c}/v.mp4"

def publish(path, cap):
    # 30.12: загрузка файлом (rupload) даёт 400 ProcessingFailedError, поэтому Instagram сам забирает файл по ссылке из временной ветки gh-tmp
    url = host(path)
    cid = api("POST", f"{G}/{UID}/media", {"media_type": "REELS", "video_url": url, "caption": cap, "share_to_feed": "true",
              "trial_params": json.dumps({"graduation_strategy": "SS_PERFORMANCE"})})["id"]
    for _ in range(80):
        st = api("GET", f"{G}/{cid}?fields=status_code,status")
        if st.get("status_code") == "FINISHED": break
        if st.get("status_code") in ("ERROR", "EXPIRED"): raise RuntimeError(f"обработка: {st}")
        time.sleep(10)
    else: raise RuntimeError("Instagram не обработал видео за 13 минут")
    do = posledniy()["permalink"]
    try: mid = api("POST", f"{G}/{UID}/media_publish", {"creation_id": cid})["id"]
    except RuntimeError as e:   # ответ с ошибкой, а пост часто всё равно выходит: проверяем, повторно не публикуем
        time.sleep(60); p = posledniy()
        if p["permalink"] != do and p.get("caption", "").strip() == cap.strip(): return p["permalink"]
        raise e
    return api("GET", f"{G}/{mid}?fields=permalink").get("permalink", mid)

def zapisat(xid, izm, novye, msg):
    """Меняет в свежей очереди только один ролик и добавляет новые из inbox: монтажные чаты тоже пишут в main."""
    for i in range(6):
        sh("git", "fetch", "-q", "--depth", "1", "origin", "main"); sh("git", "checkout", "-q", "-B", "main", "FETCH_HEAD")
        q = json.load(open(Q)); est = {x["id"] for x in q}
        q += [n for n in novye if n["id"] not in est]
        for x in q:
            if x["id"] == xid: x.update(izm)
        json.dump(q, open(Q, "w"), ensure_ascii=False, indent=1)
        sh(*GIT, "commit", "-qam", msg)
        try: return sh("git", "push", "-q", "origin", "HEAD:main")
        except subprocess.CalledProcessError: time.sleep(5 + i * 5)
    raise RuntimeError("очередь не записалась в GitHub")

glav = open("publisher/GLAVNYI.txt").read().strip()
if glav != "github" and not DRY: note(f"публикует {glav}, не я"); sys.exit()
now = datetime.now(timezone.utc); q = json.load(open(Q))
if os.environ.get("SLOT") == "1" and now.astimezone(YER).hour % 4 not in (1, 2): note("не час слота"); sys.exit()   # слоты 01, 05, 09, 13, 17, 21 и час после
proby = [datetime.fromisoformat(x["published_at"]) for x in q if x["status"] == "published" and x.get("published_at")]
if proby and now - max(proby) < timedelta(minutes=200) and not DRY: note("с последнего ролика меньше 200 минут"); sys.exit()

sh("git", "fetch", "-q", "--depth", "1", "origin", "inbox:refs/remotes/origin/inbox")
ib = json.loads(sh("git", "show", "origin/inbox:inbox.json")); files = sh("git", "ls-tree", "-r", "--name-only", "origin/inbox").decode().split()
novye, have = [], {x.get("name") for x in q}
for e in ib:
    n = e["name"]
    if n in have or f"v/{n}.mp4" not in files: continue
    for k in range(1, 6):
        it = {"id": f"{n}_u{k}", "name": n, "src": f"{P}/src_{n}.mp4", "variant": k, "caption": e["caption"], "status": "ready"}
        it["file"] = it["src"] if k == 1 else f"{P}/out2/{n}_m{k}_{'ABCD'[k-2]}.mp4"
        if e.get("card"): it["card"] = e["card"]
        if k > 1: it.update(med="ABCD"[k-2], och=40 + k * 10)
        if k == 1 and e.get("posted_by_ahmed"): it.update(status="published", published_at=e["posted_by_ahmed"], post="выложил Ахмед")
        novye.append(it)
q += novye
def mogu(x): return f"v/{x['name']}.mp4" in files and (x["id"].endswith("_u1") or x.get("med")) and not x.get("chb")
nelzya = sorted({x["name"] for x in q if x["status"] == "ready" and not mogu(x)})
if nelzya: print("нет исходника в inbox, пропускаю:", nelzya)
json.dump([dict(x, status="skip") if x["status"] == "ready" and not mogu(x) else x for x in q], open(f"{P}/queue.json", "w"), ensure_ascii=False)
xid = sh("python3", "publisher/pick.py").decode().split()[-1]
ost = sum(x["status"] == "ready" and x["id"].endswith("_u1") for x in q)
if xid == "NONE": note(f"подходящих роликов нет, новых осталось {ost}"); sys.exit()
x = next(i for i in q if i["id"] == xid)
if not SLOVO.search(x["caption"]):
    issue(f"Рилс {xid}: в подписи нет слова", "Не публикую, пока в подписи нет кодового слова."); sys.exit(1)
src = f"{P}/src_{x['name']}.mp4"
with open(src, "wb") as f: f.write(sh("git", "show", f"origin/inbox:v/{x['name']}.mp4"))
video = src
if x.get("med"):
    sh("python3", "publisher/uniq2.py", src, x["name"], str(x["variant"]), x["med"]); video = f"{P}/out2/{x['name']}_m{x['variant']}_{x['med']}.mp4"
inf = json.loads(sh("ffprobe", "-v", "error", "-show_entries", "stream=codec_type,width,height:format=duration", "-of", "json", video))
v = next(s for s in inf["streams"] if s["codec_type"] == "video"); dur = float(inf["format"]["duration"])
assert any(s["codec_type"] == "audio" for s in inf["streams"]) and dur > 5 and v["height"] > v["width"], f"битый файл: {inf}"
note(f"слот {now.astimezone(YER):%H:%M}: {xid}, {dur:.0f} с, {v['width']}x{v['height']}, {os.path.getsize(video)/1e6:.0f} МБ, новых осталось {ost}")
if DRY:   # холостой прогон: заодно собрать одну копию
    k = next((i for i in q if i["status"] == "ready" and i.get("med") and mogu(i)), None)
    if k and not x.get("med"):
        ks = f"{P}/src_{k['name']}.mp4"; open(ks, "wb").write(sh("git", "show", f"origin/inbox:v/{k['name']}.mp4"))
        sh("python3", "publisher/uniq2.py", ks, k["name"], str(k["variant"]), k["med"])
        kf = f"{P}/out2/{k['name']}_m{k['variant']}_{k['med']}.mp4"
        note(f"копия {k['id']}: {os.path.getsize(kf)/1e6:.0f} МБ, " + sh("ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", kf).decode().strip() + " с")
    sys.exit()
def ubrat():
    try: sh("git", "push", "-q", "origin", "--delete", "gh-tmp")
    except Exception: pass
try: link = publish(video, x["caption"]); ubrat()
except Exception as e:
    ubrat()
    zapisat(xid, {"status": "error", "error": str(e)[:1500]}, novye, f"error {xid}")
    issue(f"Рилс {xid} не вышел", f"Повторять не стал, следующий слот возьмёт другой ролик.\n\n```\n{e}\n```"); sys.exit(1)
note(f"вышел {link}")
zapisat(xid, {"status": "published", "post": link, "published_at": datetime.now(YER).isoformat(timespec="seconds")}, novye, f"published {xid}")
if xid.endswith("_u1") and ost - 1 <= 3: issue("Новых роликов осталось мало", f"Осталось {ost-1}. Нужна съёмка, иначе будут выходить только копии.")
