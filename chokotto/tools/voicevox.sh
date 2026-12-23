#!/usr/bin/env bash
# VOICEVOX エンジンを用意して :50021 で動かす。動いていれば何もしない。
#   voicevox.sh install  … 入れるだけ（約2GB）
#   voicevox.sh          … 入っていなければ入れて、起動する
set -euo pipefail
VER=cpu-ubuntu22.04-0.26.2
DIR="${VOICEVOX_DIR:-$HOME/.cache/voicevox}"; RUN="$DIR/opt/voicevox_engine/run"
install_engine() {
  [ -x "$RUN" ] && return 0
  mkdir -p "$DIR"
  # Docker が無くても動くように、公式イメージの中身だけを取り出す
  python3 -I - "$VER" "$DIR" <<'PY'
import hashlib,json,platform,subprocess,sys,urllib.request as u
ver,out=sys.argv[1:];R='voicevox/voicevox_engine';arch={'x86_64':'amd64','aarch64':'arm64'}[platform.machine()]
tok=json.load(u.urlopen(f'https://auth.docker.io/token?service=registry.docker.io&scope=repository:{R}:pull'))['token']
class NoAuthRedirect(u.HTTPRedirectHandler):
    def redirect_request(s,*a):
        r=super().redirect_request(*a)
        if r: r.headers.pop('Authorization',None);r.unredirected_hdrs.pop('Authorization',None)
        return r
o=u.build_opener(NoAuthRedirect)
def get(p,acc='*/*'): return o.open(u.Request(f'https://registry-1.docker.io/v2/{R}/{p}',headers={'Authorization':'Bearer '+tok,'Accept':acc}))
ix=json.load(get('manifests/'+ver,'application/vnd.oci.image.index.v1+json, application/vnd.docker.distribution.manifest.list.v2+json'))
d=next(m['digest'] for m in ix['manifests'] if m['platform']['architecture']==arch)
mf=json.load(get('manifests/'+d,'application/vnd.oci.image.manifest.v1+json, application/vnd.docker.distribution.manifest.v2+json'))
L=max(mf['layers'],key=lambda l:l['size']);print(f"VOICEVOX を取得中 {L['size']/1e9:.1f}GB",flush=True)
t=subprocess.Popen(['tar','xz','-C',out],stdin=subprocess.PIPE);h=hashlib.sha256();r=get('blobs/'+L['digest'])
while b:=r.read(1<<20): h.update(b);t.stdin.write(b)
t.stdin.close();assert t.wait()==0,'展開に失敗';assert 'sha256:'+h.hexdigest()==L['digest'],'ファイルが壊れています'
PY
  [ -x "$RUN" ] || { echo "VOICEVOX が見つかりません: $RUN"; exit 1; }
}
up() { curl -fs -m 3 http://127.0.0.1:50021/version >/dev/null 2>&1; }
if [ "${1:-}" = install ]; then install_engine; echo "VOICEVOX 準備OK"; exit 0; fi
up && { echo "VOICEVOX 起動済み"; exit 0; }
install_engine
nohup "$RUN" --host 127.0.0.1 --port 50021 > /tmp/voicevox.log 2>&1 &
for _ in $(seq 90); do up && { echo "VOICEVOX 起動"; exit 0; }; sleep 1; done
echo "起動しません。/tmp/voicevox.log を見てください"; tail -5 /tmp/voicevox.log; exit 1
