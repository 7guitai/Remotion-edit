#!/usr/bin/env bash
# 全エピソード共通のフォント・効果音・gsap を chokotto/shared に集める
set -euo pipefail
cd "$(dirname "$0")/.."; mkdir -p shared/f shared/se
G=https://raw.githubusercontent.com/google/fonts/main/ofl
get() { [ -s "$1" ] || { curl -fsSL --retry 3 -A Mozilla -e https://soundeffect-lab.info/ -o "$1.tmp" "$2" && mv "$1.tmp" "$1"; }; }
get shared/f/KleeOne-SemiBold.ttf $G/kleeone/KleeOne-SemiBold.ttf
get shared/f/Dela.ttf $G/delagothicone/DelaGothicOne-Regular.ttf
if [ ! -s shared/f/Noto900.ttf ]; then
  u=$(curl -fsSL 'https://fonts.googleapis.com/css2?family=Noto+Sans+JP:wght@900' | grep -o 'https://[^)]*\.ttf' | head -1); get shared/f/Noto900.ttf "$u"; fi
# 効果音ラボ。足りない音はここに名前を足す（https://soundeffect-lab.info/）
for s in chan-chan1 correct1 correct2 don-1 flash1 gogogogo1 heart2 incorrect1 kira2 pafu1 papa1 peta1 shock1 shock2 stupid2 stupid3 surprise1 text-impact3 tin1; do
  get shared/se/$s.mp3 https://soundeffect-lab.info/sound/anime/mp3/$s.mp3 || echo "取れなかった効果音: $s"; done
[ -s shared/se/se_whoosh.wav ] || python3 - <<'PY'
# 短い合成音（風切り・カチ・鉛筆）
import numpy as np,wave
SR=48000;r=np.random.default_rng(3)
def save(n,x):
    x=x/np.abs(x).max()*.8;w=wave.open(f'shared/se/{n}.wav','wb');w.setnchannels(1);w.setsampwidth(2);w.setframerate(SR);w.writeframes((x*32767).astype('<i2').tobytes());w.close()
t=np.arange(int(.35*SR))/SR;x=np.convolve(r.normal(size=len(t)),np.ones(24)/24,'same');save('se_whoosh',x*np.sin(np.pi*t/.35)**2)
t=np.arange(int(.05*SR))/SR;save('se_tick',np.sin(2*np.pi*2400*t)*np.exp(-t*160))
t=np.arange(int(.28*SR))/SR;save('se_pencil',np.diff(r.normal(size=len(t)+1))*(.4+.6*np.abs(np.sin(2*np.pi*9*t)))*np.sin(np.pi*t/.28))
PY
cp -n node_modules/gsap/dist/gsap.min.js shared/ 2>/dev/null || true
[ -s shared/gsap.min.js ] || { echo "先に chokotto で npm install"; exit 1; }
echo "共通素材 OK"
