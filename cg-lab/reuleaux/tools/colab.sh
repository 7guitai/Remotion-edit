#!/bin/bash
# Colab CLI でのレンダリングをまとめて行う（tools/README_colab.md）
#   bash tools/colab.sh up       # GPU のセッションを作り、bundle を分割アップロードしてレンダリング開始
#   bash tools/colab.sh status   # 進み具合
#   bash tools/colab.sh fetch    # 完成した frames.mp4 を render/ に受け取る
#   bash tools/colab.sh pull     # 描けたフレームを JPEG にして render/jpg/ に取り込む（セッションが切れても失わない）
#   bash tools/colab.sh encode   # render/jpg/ から render/frames.mp4 を作る（pull で全部そろったとき）
#   bash tools/colab.sh stop     # セッションを止める（止めないとコンピューティングユニットを使い続ける）
set -e
cd "$(dirname "$0")/.."
export PYTHON_KEYRING_BACKEND=${PYTHON_KEYRING_BACKEND:-keyrings.alt.file.PlaintextKeyring}
SES=${SES:-ru}
TMP=$(mktemp -d)
trap 'rm -rf $TMP' EXIT
run_py() { colab exec -s $SES -f "$1" < /dev/null; }

case "$1" in
up)
  # 手元に取り込み済みのフレームは描かない
  mkdir -p render/jpg
  python3 - <<'PY'
import glob, os
done = {int(os.path.basename(p)[1:5]) for p in glob.glob("render/jpg/f*.jpg")}
allf = [int(x) for x in open("render/bundle/list.all").read().split()] if os.path.exists("render/bundle/list.all") else None
if allf is None:
    allf = [int(x) for x in open("render/bundle/list.txt").read().split()]
    open("render/bundle/list.all", "w").write("\n".join(map(str, allf)))
need = [f for f in allf if f not in done]
open("render/bundle/list.txt", "w").write("\n".join(map(str, need)))
print("need", len(need), "of", len(allf))
PY
  tar czf render/bundle.tgz -C render bundle
  colab sessions < /dev/null | grep -q "\[$SES\]" || for g in ${GPUS:-L4 A100 T4}; do
    colab new -s $SES --gpu $g < /dev/null && break
  done
  # 1ファイルの上限があるので 20MB ずつ送ってから向こうでつなぐ
  (cd $TMP && split -b 20M "$OLDPWD/render/bundle.tgz" p_)
  for f in $TMP/p_*; do colab upload -s $SES $f /content/$(basename $f) < /dev/null; done
  colab upload -s $SES tools/colab_render.sh /content/render.sh < /dev/null
  cat > $TMP/go.py <<'PY'
import subprocess
print(subprocess.run("cd /content && cat p_* > bundle.tgz && rm p_* && md5sum bundle.tgz", shell=True, capture_output=True, text=True).stdout)
subprocess.Popen(["bash", "/content/render.sh"], stdin=subprocess.DEVNULL, stdout=open("/content/render.out", "w"),
                 stderr=subprocess.STDOUT, start_new_session=True)
print("launched")
PY
  md5sum render/bundle.tgz
  run_py $TMP/go.py ;;
status)
  cat > $TMP/st.py <<'PY'
import subprocess
print(subprocess.run("head -3 /content/progress.log; tail -2 /content/progress.log; ls /content/frames | wc -l", shell=True, capture_output=True, text=True).stdout)
PY
  run_py $TMP/st.py ;;
pull)
  cat > $TMP/pk.py <<'PY'
import subprocess
print(subprocess.run(r'''cd /content && touch pulled.txt && rm -rf pull && mkdir pull &&
ls frames | grep -E '^f[0-9]{4}\.png$' | sort > now.txt; comm -23 now.txt <(sort pulled.txt) > new.txt;
python3 -c "
from PIL import Image
for n in open('new.txt').read().split():
    Image.open('frames/'+n).convert('RGB').save('pull/'+n[:-4]+'.jpg', quality=95, subsampling=0)
" && tar cf pull.tar -C pull . && wc -l < new.txt''', shell=True, executable="/bin/bash", capture_output=True, text=True))
PY
  run_py $TMP/pk.py
  colab download -s $SES /content/pull.tar $TMP/pull.tar < /dev/null
  mkdir -p render/jpg && tar xf $TMP/pull.tar -C render/jpg
  cat > $TMP/ack.py <<'PY'
import subprocess
subprocess.run("cd /content && cat new.txt >> pulled.txt && rm -rf pull pull.tar", shell=True)
PY
  run_py $TMP/ack.py
  echo "local jpg $(ls render/jpg | wc -l)" ;;
encode)
  ffmpeg -loglevel error -y -framerate 24 -start_number 1 -i render/jpg/f%04d.jpg -c:v libx264 -crf 10 -preset slow -pix_fmt yuv420p render/frames.mp4
  ls -la render/frames.mp4 ;;
fetch)
  colab download -s $SES /content/frames.mp4 render/frames.mp4 < /dev/null && ls -la render/frames.mp4 ;;
stop)
  colab stop -s $SES < /dev/null ;;
*) sed -n 2,7p "$0" ;;
esac
