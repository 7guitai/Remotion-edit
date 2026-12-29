# fin.sh DIR NAME : encode + loudness + copy to project files
cd $1; O=/mnt/project-files/zatsugaku/$3; mkdir -p $O/src
G=$(ffmpeg -v info -i audio/mix.wav -af loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json -f null - 2>&1 | python3 -c "
import sys,json;t=sys.stdin.read();j=json.loads(t[t.rindex('{'):t.rindex('}')+1]);print(f\"measured_I={j['input_i']}:measured_TP={j['input_tp']}:measured_LRA={j['input_lra']}:measured_thresh={j['input_thresh']}:offset={j['target_offset']}\")")
ffmpeg -y -v error -framerate 30 -i out/f/%05d.jpg -i audio/mix.wav -af "loudnorm=I=-14:TP=-1.5:LRA=11:$G,aresample=48000" -c:v libx264 -preset veryfast -crf 20 -pix_fmt yuv420p -c:a aac -b:a 192k -shortest -movflags +faststart out/final.mp4
ffprobe -v error -show_entries stream=codec_name,width,height,nb_frames,duration -of csv out/final.mp4; ls -la out/final.mp4
ffmpeg -v info -i out/final.mp4 -af ebur128=peak=true -vn -f null - 2>&1 | grep -E "I:|Peak:" | tail -2
ffmpeg -y -v error -i out/final.mp4 -vf "fps=1/1.4,scale=200:-1,tile=10x5" -frames:v 1 /tmp/fin-$3.jpg
ffmpeg -y -v error -i out/final.mp4 -c:v libx264 -preset veryfast -crf 28 -pix_fmt yuv420p -c:a copy -movflags +faststart "$O/$2.mp4"
cp description.txt audio/timing.json $O/; cp src/* $O/src/; ls -la "$O/$2.mp4"
