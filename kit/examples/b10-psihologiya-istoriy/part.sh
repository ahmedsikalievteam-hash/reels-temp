# part.sh ВЕРСИЯ НОМЕР_КУСКА: пересобрать одну четверть
cd /home/claude/edit/b10; V=$1; k=$2; N=$(python3 -c "import json;print(sum(b-a for a,b in json.load(open('cuts.json'))['frames']))"); A=$((N*k/4)); B=$((N*(k+1)/4)); D=$((B-A))
for j in 0 1 2 3; do python3 render.py go $((A+D*j/4)) $((A+D*(j+1)/4)) h$j.mp4 & done; wait
printf "file 'h0.mp4'\nfile 'h1.mp4'\nfile 'h2.mp4'\nfile 'h3.mp4'\n" > hl.txt; ffmpeg -v error -y -f concat -safe 0 -i hl.txt -c copy p$k.mp4
ffmpeg -v error -y -f concat -safe 0 -i pl.txt -i mix.wav -c:v copy -c:a aac -b:a 256k -shortest -movflags +faststart b10_$V.mp4 && ls -la b10_$V.mp4 && echo ГОТОВО
