"""YouTube の概要欄を out/<id>-description.txt に書き出す。

  python3 scripts/make_description.py <id>
本文はエピソードの description（「オリジナルのフィクションです」を必ず入れる）、
そのあとに使用素材（VOICEVOX の声・BGM・いらすとや）とハッシュタグを自動で付ける。
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def main(eid: str) -> None:
    ep = json.loads((ROOT / "src" / "episodes" / f"{eid}.json").read_text(encoding="utf-8"))
    lines = []
    if ep.get("description"):
        lines += [ep["description"], ""]
    lines += ["▼ 使用素材"]
    if ep.get("voice"):
        names = [ep["voice"]["name"]] + [n for n in ep.get("voiceNames", []) if n != ep["voice"]["name"]]
        lines.append("音声：" + "、".join(f"VOICEVOX:{n}" for n in names))
    if ep.get("bgm"):
        lines.append("BGM：" + "、".join(f"{b['credit']}「{b['title']}」" for b in [ep["bgm"], ep.get("bgm2"), ep.get("bgm3")] if b))
    if ep.get("seCredit"):
        lines.append(f"効果音：{ep['seCredit']}")
    if ep.get("illustrations"):
        lines.append("イラスト：" + "、".join(dict.fromkeys(i.get("credit", "いらすとや") for i in ep["illustrations"].values())))
    if ep.get("bgCredit"):
        lines.append(f"背景：{ep['bgCredit']}")
    lines.append("")
    if ep.get("hashtags"):
        lines.append(" ".join(f"#{t}" for t in ep["hashtags"]))
    out = ROOT / "out" / f"{ep['id']}-description.txt"
    out.parent.mkdir(exist_ok=True)
    out.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(out.read_text(encoding="utf-8"))


if __name__ == "__main__":
    main(sys.argv[1])
