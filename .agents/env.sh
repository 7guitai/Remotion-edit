# source して使う:  . .agents/env.sh
# Remotion に渡す Chrome（ヘッドレス版）を探す。見つからなければ空のままにして、Remotion が自分で用意する。
if [ -z "${REMOTION_BROWSER:-}" ]; then
  for _c in /opt/pw-browsers "${PLAYWRIGHT_BROWSERS_PATH:-/nonexistent}" "$HOME/.cache/ms-playwright"; do
    _b=$(find -L "$_c" -maxdepth 3 -name 'chrome-headless-shell' -type f 2>/dev/null | sort | tail -1)
    [ -z "$_b" ] && _b=$(find -L "$_c" -maxdepth 3 -name 'headless_shell' -type f 2>/dev/null | sort | tail -1)
    [ -n "$_b" ] && { export REMOTION_BROWSER="$_b"; break; }
  done
fi
unset _c _b
export VOICEVOX_URL=http://127.0.0.1:50021 VOICEVOX_API_URL=http://127.0.0.1:50021
