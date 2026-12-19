"""Публикатор пробных рилсов @sikalievv. Работает на GitHub Actions без Claude.
Правила Ахмеда (13.12):
- слот каждые 4 часа, ролики чередуются (тот же ролик подряд — только если больше нечего);
- не больше 2 новых уникальных роликов (копия 1) в сутки по Еревану;
- копия 2 — через 48 ч после копии 1, в приоритете; копия k только после копии k-1; копии 3+ когда угодно;
- всё пробными (trial, SS_PERFORMANCE), подпись из очереди.
Видео каждой копии лежит в отдельной ветке v/<id> (файл video.mp4), после публикации ветка удаляется."""
import json, os, re, subprocess, sys, time, urllib.request, urllib.parse, urllib.error
from datetime import datetime, timedelta, timezone

Q = "publisher/queue.json"
YER = timezone(timedelta(hours=4))
TOKEN = os.environ.get("IG_TOKEN", "").strip()
FORCE = (os.environ.get("FORCE_ID") or "").strip()
now = datetime.now(timezone.utc)

def sh(*a): return subprocess.run(a, check=True, capture_output=True, text=True).stdout
def grp(i): m = re.match(r"(.+)_u(\d+)$", i); return m.group(1), int(m.group(2))

def pick(q):
    pub = {grp(x["id"]): datetime.fromisoformat(x["published_at"]) for x in q if x.get("published_at")}
    last = max(pub.items(), key=lambda kv: kv[1], default=None)
    if last and now - last[1] < timedelta(minutes=200) and not FORCE:
        return None, "последняя публикация была меньше 200 минут назад"
    last_g = last[0][0] if last else None
    today = now.astimezone(YER).date()
    new_today = sum(1 for (g, k), t in pub.items() if k == 1 and t.astimezone(YER).date() == today)
    c = []
    for i, x in enumerate(q):
        if x["status"] != "ready": continue
        if FORCE:
            if x["id"] == FORCE: return x, ""
            continue
        g, k = grp(x["id"])
        if k == 1:
            if new_today < 2: c.append((1, i, x, g))
        elif (g, k - 1) in pub:
            if k == 2:
                if now - pub[(g, 1)] >= timedelta(hours=48): c.append((0, i, x, g))
            else: c.append((2, i, x, g))
    c.sort(key=lambda t: (t[0], t[1]))
    p = next((t for t in c if t[3] != last_g), c[0] if c else None)
    return (p[2], "") if p else (None, "нет подходящих роликов в очереди")

def api(method, url, data=None, headers=None, body=None):
    if data is not None: body = urllib.parse.urlencode(data).encode()
    req = urllib.request.Request(url, data=body, method=method, headers=headers or {})
    try:
        with urllib.request.urlopen(req, timeout=600) as r: return json.loads(r.read() or b"{}")
    except urllib.error.HTTPError as e:
        raise RuntimeError(f"{e.code} {url.split('?')[0]}: {e.read().decode()[:500]}")

def publish(path, caption):
    # The token may be an Instagram-Login token (graph.instagram.com) or a Facebook one (graph.facebook.com):
    # try both hosts and every way to get the account id, keep the first that accepts the container.
    errs = []; cid = None
    for host in ("https://graph.instagram.com/v21.0", "https://graph.facebook.com/v21.0"):
        ids = []
        if os.environ.get("IG_USER_ID", "").strip(): ids.append(os.environ["IG_USER_ID"].strip())
        for q_ in ("me?fields=user_id", "me?fields=id"):
            try:
                r = api("GET", f"{host}/{q_}&access_token={TOKEN}"); ids.append(str(r.get("user_id") or r.get("id")))
            except Exception as e: errs.append(str(e)[:200])
        try:
            for pg in api("GET", f"{host}/me/accounts?fields=instagram_business_account&access_token={TOKEN}").get("data", []):
                if pg.get("instagram_business_account"): ids.append(pg["instagram_business_account"]["id"])
        except Exception as e: errs.append(str(e)[:200])
        for uid in dict.fromkeys(i for i in ids if i and i != "None"):
            try:
                cid = api("POST", f"{host}/{uid}/media", {"media_type": "REELS", "upload_type": "resumable", "caption": caption,
                          "share_to_feed": "true", "trial_params": json.dumps({"graduation_strategy": "SS_PERFORMANCE"}),
                          "access_token": TOKEN})["id"]
                print("host", host, "uid", uid); break
            except Exception as e: errs.append(f"{uid}: {str(e)[:300]}")
        if cid: break
    if not cid: raise RuntimeError("\n".join(errs))
    size = os.path.getsize(path)
    with open(path, "rb") as f:
        r = api("POST", f"https://rupload.facebook.com/ig-api-upload/v21.0/{cid}", body=f.read(),
                headers={"Authorization": f"OAuth {TOKEN}", "offset": "0", "file_size": str(size)})
    if not r.get("success", True): raise RuntimeError(f"upload: {r}")
    for _ in range(60):
        st = api("GET", f"{host}/{cid}?fields=status_code,status&access_token={TOKEN}")
        if st.get("status_code") == "FINISHED": break
        if st.get("status_code") in ("ERROR", "EXPIRED"): raise RuntimeError(f"обработка: {st}")
        time.sleep(15)
    else: raise RuntimeError("Instagram слишком долго обрабатывает видео")
    mid = api("POST", f"{host}/{uid}/media_publish", {"creation_id": cid, "access_token": TOKEN})["id"]
    try: link = api("GET", f"{host}/{mid}?fields=permalink&access_token={TOKEN}").get("permalink", "")
    except Exception: link = ""
    return link

def issue(title, body):
    try:
        api("POST", f"https://api.github.com/repos/{os.environ['REPO']}/issues",
            body=json.dumps({"title": title, "body": body}).encode(),
            headers={"Authorization": f"Bearer {os.environ['GH_TOKEN']}", "Accept": "application/vnd.github+json"})
    except Exception as e: print("issue failed", e)

def save(q, msg):
    json.dump(q, open(Q, "w"), ensure_ascii=False, indent=1)
    sh("git", "-c", "user.name=publisher", "-c", "user.email=publisher@local", "commit", "-qam", msg)
    for _ in range(3):
        try: sh("git", "pull", "-q", "--rebase", "origin", "main"); sh("git", "push", "-q", "origin", "HEAD:main"); return
        except subprocess.CalledProcessError: time.sleep(5)

q = json.load(open(Q))
x, why = pick(q)
if not x: print("Пропуск:", why); sys.exit(0)
print("Слот:", x["id"])
if not TOKEN: issue("Публикатор: нет ключа IG_TOKEN", "Добавь секрет IG_TOKEN в Settings → Secrets → Actions."); sys.exit(1)
br = f"v/{x['id']}"
try:
    sh("git", "fetch", "-q", "--depth", "1", "origin", f"{br}:{br}")
    sh("git", "--work-tree=/tmp", "checkout", br, "--", "video.mp4"); sh("git", "reset", "-q")
    link = publish("/tmp/video.mp4", x["caption"])
except Exception as e:
    x["status"] = "error"; x["error"] = str(e)[:4000]
    save(q, f"error {x['id']}")
    issue(f"Публикатор: ошибка {x['id']}", f"Ролик не вышел, повторять не стал.\n\n```\n{e}\n```")
    sys.exit(1)
x.update(status="published", published_at=now.astimezone(YER).isoformat(timespec="minutes"), post=link)
save(q, f"published {x['id']}")
try: sh("git", "push", "-q", "origin", "--delete", br)
except Exception: pass
print("Вышел:", link)
