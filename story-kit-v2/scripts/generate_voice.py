"""台本の読み上げを VOICEVOX で作る → public/voice/<id>/NNN.wav（NNN＝カットの番号）

  python3 scripts/generate_voice.py <id>            # 全カットを作る
  python3 scripts/generate_voice.py <id> --kana     # 作らずに、読み（カタカナ）だけ表示して誤読を確認
  python3 scripts/generate_voice.py <id> --only 3 7 # 指定したカットだけ作り直す

VOICEVOX（アプリか Docker のエンジン）を http://127.0.0.1:50021 で起動しておくこと。
声はエピソードの voice（例：冥鳴ひまり speaker 14・1.05倍）。読み上げる文は speech（なければ text）。
endCard（最後の言葉）も読む。読ませたくないカットは "speech": "" にする。
"""
import argparse
import json
import sys
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
URL = "http://127.0.0.1:50021"
AIVIS = "http://127.0.0.1:10101"  # AivisSpeech Engine（VOICEVOX 互換 API）。speaker が 1 億以上なら AivisSpeech の声


def base(speaker: int) -> str:
    return AIVIS if speaker >= 100_000_000 else URL


def post(path: str, data: bytes | None = None, json_body=None, speaker: int = 0):
    req = urllib.request.Request(
        base(speaker) + path,
        data=json.dumps(json_body).encode() if json_body is not None else data,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=120) as res:
        return res.read()


def query(text: str, speaker: int) -> dict:
    q = urllib.parse.urlencode({"text": text, "speaker": speaker})
    return json.loads(post(f"/audio_query?{q}", speaker=speaker))


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("episode")
    p.add_argument("--kana", action="store_true", help="読みだけ表示する（音声は作らない）")
    p.add_argument("--only", type=int, nargs="*", help="作り直すカットの番号")
    a = p.parse_args()
    try:
        urllib.request.urlopen(URL + "/version", timeout=3)
    except Exception:
        sys.exit(f"VOICEVOX に接続できません（{URL}）。アプリか Docker のエンジンを起動してください")
    ep = json.loads((ROOT / "src" / "episodes" / f"{a.episode}.json").read_text(encoding="utf-8"))
    v = ep.get("voice") or {"speaker": 14, "speed": 1.05}
    out_dir = ROOT / "public" / "voice" / ep["id"]
    out_dir.mkdir(parents=True, exist_ok=True)
    for i, s in enumerate(ep["slides"]):
        if a.only is not None and i not in a.only:
            continue
        text = s.get("speech", s["text"]).replace("\n", "")
        out = out_dir / f"{i:03d}.wav"
        if not text:
            out.unlink(missing_ok=True)
            continue
        spk = s.get("speaker", v["speaker"])  # カットごとに声を変えられる（sukatto のセリフなど）
        q = query(text, spk)
        if a.kana:
            print(f"{i:3d} [{spk}] {q['kana']}\n    {text}")
            continue
        q["speedScale"] = s.get("speed", v.get("speed", 1.05))
        # 感情の強いセリフだけ、抑揚と高さを少し上げる（同じ話し手の声のまま）
        if "intonation" in s:
            q["intonationScale"] = s["intonation"]
        if "pitch" in s:
            q["pitchScale"] = s["pitch"]
        if ep.get("style") == "chokotto":
            # v2：0 秒目から声が出るように頭の無音をほぼ無くし、文の間は合計 0.1 秒くらいに詰める
            q["prePhonemeLength"] = 0.02
            q["postPhonemeLength"] = 0.05
            q["pauseLengthScale"] = 0.6  # 「、」の間も詰める
        else:
            q["prePhonemeLength"] = 0.05
            q["postPhonemeLength"] = 0.1
        out.write_bytes(post(f"/synthesis?speaker={spk}", json_body=q, speaker=spk))
        if s.get("pitchShift"):
            # 声の高さだけ変える（半音単位・速さはそのまま）。AivisSpeech は pitchScale が効かないので ffmpeg で
            import subprocess
            r = 2 ** (s["pitchShift"] / 12)
            tmp = out.with_suffix(".tmp.wav")
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(out), "-af",
                            f"asetrate=44100*{r},aresample=44100,atempo={1 / r}", str(tmp)], check=True)
            tmp.replace(out)
        print(f"  {out.relative_to(ROOT)}  {text}")


if __name__ == "__main__":
    main()
