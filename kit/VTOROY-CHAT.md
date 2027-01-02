# Второй монтажный чат (с 21.12.2026)

Ахмед монтирует ролики параллельно в двух чатах. Главный чат публикует пробные (там лежит ключ Instagram, сюда его НЕ переносить и не просить). Этот чат только монтирует.

## Старт (один раз за чат)
1. add_repo(owner=ahmedsikalievteam-hash, repo=reels-temp, access=push), клон в /home/claude/reels-temp.
2. `cd /home/claude/reels-temp && bash kit/setup.sh` — шрифты, GigaAM, LaMa, mediapipe.
3. Прочитать kit/PORYADOK.md (главный документ), потом CLAUDE.md и самую новую pravila-montazha-v*.md, library/priemy.md. Примеры прошлых монтажей — kit/examples/r1…r8 (r8 = «Контраст» v4, самый свежий процесс: GigaAM → plan_cuts.py → render.py → tools/editor_check.py).

4. Открыть Ахмеду доску «Конвейер рилсов» инструментом open_artifact (slug 60bb4e62-c723-42ca-b926-1e0f9c8649b6): она должна быть в артефактах каждого монтажного чата.

## Каждый ролик
- Ахмед шлёт 2 видео: первое — референс, второе — его исходник. Сразу tools/kachestvo.py: «СТОП» — попросить ссылку iCloud на оригинал (tools/icloud.js). «Можно» — сразу разбирать и показать лист «автор и мы», ролик собирать после «ок».
- Папка /home/claude/edit/b<N> (буква b, чтобы не путать с главным чатом).
- Дальше строго по шагам kit/PORYADOK.md через паспорт: tools/rolik.py (start → ok → pravka/sdelano → gotovo → utverdil).
- Доска «Конвейер рилсов» (артефакт 60bb4e62-c723-42ca-b926-1e0f9c8649b6, коллекция reels): карточку ведёшь сам, как в правилах. Двигать существующую карточку, вторую не заводить.

## Когда Ахмед утвердил ролик
Передать в очередь пробных главного чата через ветку inbox:
```
cd /home/claude/reels-temp && NAME=<латиница_без_пробелов>
git fetch -q origin inbox && git worktree add -q -f /tmp/inbox FETCH_HEAD && cd /tmp/inbox && git checkout -q -B inbox
mkdir -p v && F="/путь/к/ролику.mp4"
# GitHub не принимает файлы >100 МБ: если ролик больше 90 МБ — пережать почти без потерь (crf 17)
[ $(stat -c%s "$F") -gt 90000000 ] && ffmpeg -v error -y -i "$F" -c:v libx264 -crf 17 -preset slow -c:a copy /tmp/small.mp4 && F=/tmp/small.mp4
cp "$F" v/$NAME.mp4
python3 - <<PY
import json,datetime;p="inbox.json";d=json.load(open(p))
d.append({"name":"$NAME","title":"<название>","caption":"<подпись по правилам «Подписи и призыв»: 2 абзаца, мостик к «КАРТА», БЕЗ регалий>","card":"<id карточки или пусто>","approved_at":datetime.datetime.now().isoformat()})
json.dump(d,open(p,"w"),ensure_ascii=False,indent=1)
PY
git add -A && git -c user.name=bot -c user.email=bot@local commit -qm "inbox $NAME" && git push -q origin inbox
```
Если Ахмед сам выложил ролик — добавь в запись "posted_by_ahmed": "<дата ISO>" (тогда главный чат начнёт с копии 2).
Главный чат забирает inbox в каждом слоте (каждые 4 ч) и ставит 5 пробных копий по общим правилам. Ахмеду сообщить одной строкой: «передал в очередь пробных».

## Новые правила от Ахмеда
Сначала решить по разделу Б фундамента: для всех или только для этого ролика. Для всех — новая версия pravila-montazha-v*.md, коммит и `git push origin HEAD:main` (перед этим `git fetch origin main && git rebase origin/main`). Главный чат подхватит.
Ключ Instagram, папку secret и публикацию здесь не трогать.
