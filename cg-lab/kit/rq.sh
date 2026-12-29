mkdir -p /tmp/rq /tmp/rqdone
while true; do N=$(ls -tr /tmp/rq | head -1); [ -z "$N" ] && { sleep 4; continue; }
bash /tmp/full.sh /home/user/$N; rm /tmp/rq/$N; touch /tmp/rqdone/$N; done
