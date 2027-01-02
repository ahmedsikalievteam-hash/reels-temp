#!/bin/bash
# GH100: файлы >90 МБ пережимаются перед загрузкой (лимит GitHub 100 МБ)
# host.sh put <file> <name>  -> prints raw URL ; host.sh clean -> wipes repo history (README only)
F=$(realpath "$2" 2>/dev/null); set -e; R=/home/claude/reels-temp; cd $R
G="git -c user.name=bot -c user.email=bot@local"
if [ "$1" = put ]; then
  git fetch -q origin main; git reset -q --hard origin/main
  if [ $(stat -c%s "$F") -gt 90000000 ]; then D=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$F"); K=$(python3 -c "print(int(min(20000,86e6*8/$D/1000-280)))"); ffmpeg -v error -y -i "$F" -c:v libx264 -preset slow -crf 17 -maxrate ${K}k -bufsize ${K}k -pix_fmt yuv420p -c:a copy -movflags +faststart /tmp/_small.mp4 </dev/null; F=/tmp/_small.mp4; fi
  cp "$F" "$R/$3"; $G add "$3"; $G commit -qm up; $G -c push.negotiate=true push -q origin HEAD:main
  echo "https://raw.githubusercontent.com/ahmedsikalievteam-hash/reels-temp/main/$3"
else
  git fetch -q origin main; OLD=$(git rev-parse origin/main); git branch -D fresh -q 2>/dev/null || true; $G checkout -q --orphan fresh; git rm -q --cached -r . >/dev/null; find . -maxdepth 1 -type f ! -name README.md ! -name CLAUDE.md ! -name "pravila-montazha-*.md" -delete
  git checkout -q origin/main -- README.md CLAUDE.md .github .claude publisher tools library kit 2>/dev/null; git checkout -q origin/main -- $(git ls-tree --name-only origin/main | grep "^pravila-montazha-") 2>/dev/null; git add README.md CLAUDE.md pravila-montazha-*.md .github .claude publisher tools library kit 2>/dev/null; $G commit -qm clean; git branch -D main -q 2>/dev/null || true; git branch -m main; $G push -q --force-with-lease=main:$OLD origin main; echo cleaned
fi
