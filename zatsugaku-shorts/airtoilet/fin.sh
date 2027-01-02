# fin.sh : fr/ + mix.wav -> out/final.mp4
mkdir -p out; G=$(ffmpeg -v info -i mix.wav -af loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json -f null - 2>&1 | python3 -c "
import sys,json;t=sys.stdin.read();j=json.loads(t[t.rindex('{'):t.rindex('}')+1]);print(f\"measured_I={j['input_i']}:measured_TP={j['input_tp']}:measured_LRA={j['input_lra']}:measured_thresh={j['input_thresh']}:offset={j['target_offset']}\")")
ffmpeg -y -v error -framerate 30 -i fr/%05d.jpg -i mix.wav -af "loudnorm=I=-14:TP=-1.5:LRA=11:$G,aresample=48000" -c:v libx264 -preset veryfast -crf 19 -pix_fmt yuv420p -c:a aac -b:a 192k -shortest -movflags +faststart out/final.mp4
ffprobe -v error -show_entries stream=codec_name,width,height,nb_frames,duration -of csv out/final.mp4; ls -la out/final.mp4
ffmpeg -v info -i out/final.mp4 -af ebur128=peak=true -vn -f null - 2>&1 | grep -E "I:|Peak:" | tail -2
