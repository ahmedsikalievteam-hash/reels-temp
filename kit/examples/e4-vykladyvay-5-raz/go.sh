N=$(python3 -c "import json;print(sum(k['b']-k['a'] for k in json.load(open('cuts.json'))))"); Q=$(( (N+3)/4 ))
for i in 0 1 2 3; do OPENCV_FOR_THREADS_NUM=1 python3 render.py part$i.mp4 $((i*Q)) $(((i+1)*Q)) > p$i.log 2>&1 & done; wait
for i in 0 1 2 3; do echo "file part$i.mp4"; done > l.txt
ffmpeg -v error -y -f concat -safe 0 -i l.txt -i mix.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -movflags +faststart $1; echo ГОТОВО
