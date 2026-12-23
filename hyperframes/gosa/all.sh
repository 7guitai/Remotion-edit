set -e
cd /home/user/w/gosa; python3 pack.py; python3 mix.py
N=$(python3 -c "import re;print(int(float(re.search(r'END=([\d.]+)',open('lines.js').read())[1])*30))"); Q=$((N/4+1))
for i in 0 1 2 3; do e=$(((i+1)*Q)); [ $e -gt $N ] && e=$N; node render.cjs $((i*Q)) $e out/p$i.mp4 & done; wait
for i in 0 1 2 3; do echo "file 'p$i.mp4'"; done > out/l.txt
ffmpeg -v error -y -f concat -safe 0 -i out/l.txt -i mix.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -shortest -movflags +faststart out/gosa.mp4; ffprobe -v error -show_entries stream=codec_type,duration,nb_frames -of csv out/gosa.mp4; ls -la out/gosa.mp4
