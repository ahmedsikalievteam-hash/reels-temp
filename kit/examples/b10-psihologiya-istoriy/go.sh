cd /home/claude/edit/b10; V=$1; N=$(python3 -c "import json;print(sum(b-a for a,b in json.load(open('cuts.json'))['frames']))")
for k in 0 1 2 3; do python3 render.py go $((N*k/4)) $((N*(k+1)/4)) p$k.mp4 & done; wait
printf "file 'p0.mp4'\nfile 'p1.mp4'\nfile 'p2.mp4'\nfile 'p3.mp4'\n" > pl.txt
ffmpeg -v error -y -f concat -safe 0 -i pl.txt -i mix.wav -c:v copy -c:a aac -b:a 256k -shortest -movflags +faststart b10_$V.mp4 && ls -la b10_$V.mp4 && echo ГОТОВО
