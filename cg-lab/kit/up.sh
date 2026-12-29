# up.sh P "2027-01-03T07:00" thumbsec tags
cd /home/user/Remotion-edit/physics-lab; npm run upload -- --video=/home/user/$1/out/final.mp4 --desc-file=/home/user/$1/description.txt --publish-at=$2:00+09:00 --thumb-sec=$3 --tags=$4,作り方,雑学,しくみ,3D,解説 --category-id=28 2>&1 | grep -E "ID|SCHED|THUMB|ERR|rror"
