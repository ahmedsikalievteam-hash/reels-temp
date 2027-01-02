cd /home/claude/edit/b7; V=$1; M=$2; N=$(python3 -c "import wave;w=wave.open('$M');print(int(w.getnframes()/w.getframerate()*30))"); Q=$(((N+3)/4))
for i in 0 1 2 3; do E=$((i*Q+Q)); [ $E -gt $N ] && E=$N; python3 film.py r $((i*Q)) $E c$i.mp4 2>/dev/null & done; wait; for i in 0 1 2 3; do echo "file c$i.mp4"; done > l.txt
ffmpeg -v error -y -f concat -safe 0 -i l.txt -i $M -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -shortest -movflags +faststart b7_v$V.mp4; ls -la b7_v$V.mp4
