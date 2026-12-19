"""効果音ラボ（soundeffect-lab.info）から v3 用の効果音セットを public/se/ に取得し、ffprobe で検証する。

  .venv/bin/python scripts/download_se.py
"""
import subprocess
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SE_DIR = ROOT / "public" / "se"
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36"

# (保存ファイル名, soundeffect-lab カテゴリ, リモートファイル名)
SE_LIST = [
    # 衝撃・怒り・対立
    ("don-1.mp3", "anime", "don-1.mp3"),
    ("doon1.mp3", "anime", "doon1.mp3"),
    ("drum-japanese1.mp3", "anime", "drum-japanese1.mp3"),
    ("drum-japanese2.mp3", "anime", "drum-japanese2.mp3"),
    ("ban1.mp3", "anime", "ban1.mp3"),
    ("jean1.mp3", "anime", "jean1.mp3"),
    ("jajean1.mp3", "anime", "jajean1.mp3"),
    ("text-impact1.mp3", "anime", "text-impact1.mp3"),
    ("text-impact2.mp3", "anime", "text-impact2.mp3"),
    ("text-impact3.mp3", "anime", "text-impact3.mp3"),
    # ショック・驚き・絶望・怖さ
    ("shock1.mp3", "anime", "shock1.mp3"),
    ("shock2.mp3", "anime", "shock2.mp3"),
    ("shock3.mp3", "anime", "shock3.mp3"),
    ("shock4.mp3", "anime", "shock4.mp3"),
    ("surprise1.mp3", "anime", "surprise1.mp3"),
    ("despair1.mp3", "anime", "despair1.mp3"),
    ("stunned1.mp3", "anime", "stunned1.mp3"),
    ("fear1.mp3", "anime", "fear1.mp3"),
    ("approaching-fear1.mp3", "anime", "approaching-fear1.mp3"),
    ("anxiety-piano1.mp3", "anime", "anxiety-piano1.mp3"),
    ("shivering1.mp3", "anime", "shivering1.mp3"),
    # ツッコミ・コミカル・ズッコケ・スカッと
    ("tsukkomi-1.mp3", "anime", "tsukkomi-1.mp3"),
    ("stupid1.mp3", "anime", "stupid1.mp3"),
    ("stupid3.mp3", "anime", "stupid3.mp3"),
    ("chan-chan1.mp3", "anime", "chan-chan1.mp3"),
    ("chan-chan2.mp3", "anime", "chan-chan2.mp3"),
    ("tin1.mp3", "anime", "tin1.mp3"),
    ("boyon1.mp3", "anime", "boyon1.mp3"),
    ("gust1.mp3", "anime", "gust1.mp3"),
    # ひらめき・キラキラ・解決・称賛
    ("flash1.mp3", "anime", "flash1.mp3"),
    ("flash2.mp3", "anime", "flash2.mp3"),
    ("kira1.mp3", "anime", "kira1.mp3"),
    ("kira2.mp3", "anime", "kira2.mp3"),
    ("eye-shine1.mp3", "anime", "eye-shine1.mp3"),
    ("shakin1.mp3", "anime", "shakin1.mp3"),
    ("papa1.mp3", "anime", "papa1.mp3"),
    ("pa1.mp3", "anime", "pa1.mp3"),
    ("correct1.mp3", "anime", "correct1.mp3"),
    ("incorrect1.mp3", "anime", "incorrect1.mp3"),
    ("school-chime1.mp3", "anime", "school-chime1.mp3"),
    ("sceneswitch1.mp3", "anime", "sceneswitch1.mp3"),
    ("drum-roll1.mp3", "anime", "drum-roll1.mp3"),
    # 通知・電話・ドア・シャッター・警報・レジ
    ("message-display1.mp3", "button", "message-display1.mp3"),
    ("decision1.mp3", "button", "decision1.mp3"),
    ("warning1.mp3", "button", "warning1.mp3"),
    ("emergency-alert1.mp3", "anime", "emergency-alert1.mp3"),
    ("mobile-phone-ringtone1.mp3", "machine", "mobile-phone-ringtone1.mp3"),
    ("mobile-phone-pickup1.mp3", "machine", "mobile-phone-pickup1.mp3"),
    ("camera-shutter1.mp3", "machine", "camera-shutter1.mp3"),
    ("door-dondon1.mp3", "various", "door-dondon1.mp3"),
    ("clearing1.mp3", "various", "clearing1.mp3"),
]


import time


def fetch_with_retry(url: str, referer: str, retries: int = 3) -> bytes:
    for attempt in range(retries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA, "Referer": referer})
            with urllib.request.urlopen(req, timeout=25) as res:
                return res.read()
        except Exception as e:
            if attempt == retries - 1:
                raise
            print(f"  retry {attempt + 1} for {url}: {e}")
            time.sleep(1.5 * (attempt + 1))
    raise RuntimeError("unreachable")


def main() -> None:
    SE_DIR.mkdir(parents=True, exist_ok=True)
    ok, ng = 0, 0
    for local_name, cat, remote_name in SE_LIST:
        out = SE_DIR / local_name
        if not out.exists() or out.stat().st_size < 1000:
            url = f"https://soundeffect-lab.info/sound/{cat}/mp3/{remote_name}"
            try:
                out.write_bytes(fetch_with_retry(url, f"https://soundeffect-lab.info/sound/{cat}/"))
                time.sleep(0.2)
            except Exception as e:
                print("FAIL download:", local_name, e)
                ng += 1
                continue
        r = subprocess.run(
            ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(out)],
            capture_output=True,
            text=True,
        )
        if r.returncode == 0 and r.stdout.strip():
            ok += 1
        else:
            ng += 1
            print("NG:", local_name, r.stderr)
            out.unlink(missing_ok=True)
    print(f"SE ready: {ok} ok, {ng} failed (total in dir: {len(list(SE_DIR.glob('*.mp3')))})")


if __name__ == "__main__":
    main()

