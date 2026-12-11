#!/usr/bin/env python3
"""episodes/<id>.json の "thumb" からサムネイル(1280x720)と概要欄テキストを作る"""
import json, subprocess, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
CHROME = "/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell"
ep_id = sys.argv[1]
ep = json.loads((ROOT / "episodes" / f"{ep_id}.json").read_text(encoding="utf-8"))
th = ep.get("thumb", {"lines": ep["title"].split("\n")})
(ROOT / "out").mkdir(exist_ok=True)
subprocess.run(["npx", "remotion", "still", "src/index.ts", "Thumb", f"out/{ep_id}-thumb.png", "--props", json.dumps(th, ensure_ascii=False),
                f"--browser-executable={CHROME}", "--log=error"], cwd=ROOT, check=True)
desc = ep.get("description", "")
chapters = []
tl = json.loads((ROOT / "public" / "timeline" / f"{ep_id}.json").read_text(encoding="utf-8"))
chapters.append("0:00 はじめに")
for s in tl["scenes"]:
    if s["template"] == "heading":
        sec = s["from"] // 30
        chapters.append(f"{sec // 60}:{sec % 60:02d} {s['title'].replace('{','').replace('}','')}")
    if s["template"] == "outro":
        sec = s["from"] // 30
        chapters.append(f"{sec // 60}:{sec % 60:02d} まとめ")
credit = ("▼クレジット\n・音声: VOICEVOX:春日部つむぎ\n・BGM: 甘茶の音楽工房\n・効果音: 効果音ラボ\n"
          "・キャラクター・イラスト: Gemini で生成したオリジナル\n・動画編集: Claude Code + Remotion\n・フォント: M PLUS Rounded 1c / Dela Gothic One (SIL OFL)")
text = f"{desc}\n\n▼チャプター\n" + "\n".join(chapters) + "\n\n" + credit + "\n\n" + " ".join(ep.get("tags", ["#AI", "#AI動画編集"])) + "\n"
(ROOT / "out" / f"{ep_id}-description.txt").write_text(text, encoding="utf-8")
print(f"out/{ep_id}-thumb.png, out/{ep_id}-description.txt")
