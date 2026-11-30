"""ショート動画の絵コンテに音声を付け、音声の長さに合わせてカードとカットの時間を決め直す。

    python3 scripts/make_short_audio.py src/reference-presets/shorts2ch/konjac-short.json
    → public/voice/<id>/<cut>_<n>.wav（VOICEVOX）、public/se/*.wav（自作の効果音）、<storyboard>.timed.json

VOICEVOX エンジンは Docker で起動しておく（docker compose up -d voicevox）。
役割ごとの話者は絵コンテの "voices" で指定する。動画の概要欄に各話者のクレジット（VOICEVOX:名前）が必要。
"""
from __future__ import annotations

import argparse
import hashlib
import json
import subprocess
import sys
import urllib.parse
import urllib.request
import wave
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PUBLIC = ROOT / "public"

LEAD_MS = 200  # カット頭から最初の発話まで
GAP_MS = 130  # 発話と発話の間
STACK_GAP_MS = 90  # 積み上げツッコミの間（短く畳みかける）
TAIL_MS = 350  # 最後の発話からカット終わりまで
END_TAIL_MS = 1300  # 動画の最後は余韻を残す


def voicevox_ok(url: str) -> bool:
    try:
        with urllib.request.urlopen(f"{url}/version", timeout=3):
            return True
    except Exception:
        return False


def synth(text: str, out: Path, url: str, v: dict) -> None:
    q = urllib.parse.urlencode({"text": text, "speaker": v["speaker"]})
    with urllib.request.urlopen(urllib.request.Request(f"{url}/audio_query?{q}", method="POST"), timeout=60) as r:
        query = json.load(r)
    query["speedScale"] = v.get("speed", 1.2)
    query["pitchScale"] = v.get("pitch", 0.0)
    query["intonationScale"] = v.get("intonation", 1.0)
    query["prePhonemeLength"] = 0.03
    query["postPhonemeLength"] = 0.08
    query["outputSamplingRate"] = 48000
    req = urllib.request.Request(f"{url}/synthesis?speaker={v['speaker']}", data=json.dumps(query).encode(),
                                 headers={"Content-Type": "application/json"}, method="POST")
    with urllib.request.urlopen(req, timeout=120) as r:
        data = r.read()
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_bytes(data)


def wav_ms(path: Path) -> int:
    with wave.open(str(path)) as w:
        return int(round(w.getnframes() * 1000 / w.getframerate()))


def make_se() -> None:
    """効果音を FFmpeg で合成する（第三者素材を使わない）。"""
    se = PUBLIC / "se"
    se.mkdir(parents=True, exist_ok=True)
    specs = {
        # カード登場: 短い上昇音
        "card-pop.wav": ("aevalsrc='0.6*sin(2*PI*(700*t+5000*t*t))*exp(-t*28)':s=48000:d=0.16", "afade=t=out:st=0.12:d=0.04"),
        # オチ: 明るい和音のジャン
        "punch.wav": ("aevalsrc='0.22*(sin(2*PI*523.25*t)+sin(2*PI*659.25*t)+sin(2*PI*783.99*t)+0.5*sin(2*PI*1046.5*t))*exp(-t*3.2)':s=48000:d=0.9",
                      "afade=t=in:d=0.005,afade=t=out:st=0.75:d=0.15"),
    }
    for name, (src, fx) in specs.items():
        out = se / name
        subprocess.run(["ffmpeg", "-hide_banner", "-v", "error", "-y", "-f", "lavfi", "-i", src, "-af", fx, "-ac", "1", str(out)],
                       check=True)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("storyboard", type=Path)
    ap.add_argument("--voicevox-url", default="http://127.0.0.1:50021")
    ap.add_argument("--force", action="store_true", help="既存の音声を作り直す")
    a = ap.parse_args()
    sb = json.loads(a.storyboard.read_text(encoding="utf-8"))
    if not voicevox_ok(a.voicevox_url):
        print("VOICEVOX エンジンに接続できません。`docker compose up -d voicevox` で起動してください", file=sys.stderr)
        return 1
    make_se()
    voices = sb["voices"]
    vdir = PUBLIC / "voice" / sb["id"]
    total = 0
    for c in sb["cuts"]:
        cards = [c["top"]] + c.get("bottom", [])
        t = LEAD_MS
        for k, card in enumerate(cards):
            v = voices[card["role"]]
            text = card.get("speech") or card["text"].replace("\n", "")
            key = hashlib.sha256(json.dumps([text, v], ensure_ascii=False, sort_keys=True).encode()).hexdigest()[:12]
            out = vdir / f"{c['id']}_{k}.wav"
            meta = out.with_suffix(".json")
            if a.force or not out.exists() or not meta.exists() or json.loads(meta.read_text())["key"] != key:
                synth(text, out, a.voicevox_url, v)
                meta.write_text(json.dumps({"key": key, "text": text, "speaker": v["name"]}, ensure_ascii=False))
            ms = wav_ms(out)
            if k > 0:
                t += STACK_GAP_MS if len(cards) >= 3 and k >= 2 else GAP_MS
            card["delay_ms"] = t
            card["voice"] = out.relative_to(PUBLIC).as_posix()
            card["voice_ms"] = ms
            t += ms
        c["duration_ms"] = t + (END_TAIL_MS if c is sb["cuts"][-1] else TAIL_MS)
        total += c["duration_ms"]
        print(f"  {c['id']}: {c['duration_ms']} ms  ({len(cards)} 発話)")
    out = a.storyboard.with_name(a.storyboard.stem + ".timed.json")
    out.write_text(json.dumps(sb, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"合計 {total / 1000:.2f} 秒 → {out}")
    if total > 60000:
        print("警告: 60 秒を超えています（YouTube ショートの上限）", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
