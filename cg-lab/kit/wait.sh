# wait.sh NAME : wait up to 9 min for render, then finish
for i in $(seq 1 76); do [ -e /tmp/rqdone/$1 ] && break; sleep 5; done
ls -t /tmp/rqdone | head -2; [ -e /tmp/rqdone/$1 ] || { echo "not yet: $1 $(ls /home/user/$1/out/f 2>/dev/null|wc -l)"; exit; }
bash /tmp/fin2.sh /home/user/$1 "$2" $1 2>&1 | tail -6
bash /mnt/project-files/analysis/scripts/freeze_check.sh /home/user/$1/out/final.mp4 2>&1 | tail -4
