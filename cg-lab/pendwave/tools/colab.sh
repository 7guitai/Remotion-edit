#!/bin/bash
# Colab CLI でのレンダリングをまとめて行う（tools/README_colab.md）
#   bash tools/colab.sh up       # GPU のセッションを作り、bundle を分割アップロードしてレンダリング開始
#   bash tools/colab.sh status   # 進み具合
#   bash tools/colab.sh fetch    # 完成した frames.mp4 を render/ に受け取る
#   bash tools/colab.sh stop     # セッションを止める（止めないとコンピューティングユニットを使い続ける）
set -e
cd "$(dirname "$0")/.."
export PYTHON_KEYRING_BACKEND=${PYTHON_KEYRING_BACKEND:-keyrings.alt.file.PlaintextKeyring}
SES=${SES:-pw}
TMP=$(mktemp -d)
trap 'rm -rf $TMP' EXIT
run_py() { colab exec -s $SES -f "$1" < /dev/null; }

case "$1" in
up)
  [ -f render/bundle.tgz ] || tar czf render/bundle.tgz -C render bundle -C .. assets
  colab sessions < /dev/null | grep -q " $SES" || for g in ${GPUS:-L4 A100 T4}; do
    timeout 150 colab new -s $SES --gpu $g < /dev/null && break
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
fetch)
  colab download -s $SES /content/frames.mp4 render/frames.mp4 < /dev/null && ls -la render/frames.mp4 ;;
stop)
  colab stop -s $SES < /dev/null ;;
*) sed -n 2,7p "$0" ;;
esac
