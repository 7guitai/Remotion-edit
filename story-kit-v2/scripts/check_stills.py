"""確認用の静止画シートを作る：各カットの 6 割の時点を書き出して 1 枚に並べる。

  python3 scripts/check_stills.py <id>              # out/<id>-sheet.png（1枚 324×576、5列）
  python3 scripts/check_stills.py <id> --phone      # スマホくらいの大きさ（横 270px）で見るシートも作る
  python3 scripts/check_stills.py <id> --at 0.95    # カットの終わりの方（メモや後から出る物を確認）

カットの長さは StoryVideo と同じ計算：6 ＋ ceil(max(seconds, 読み上げ＋0.8秒) × 30) フレーム。
"""
import argparse
import json
import math
import shutil
import subprocess
import wave
from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent.parent


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("episode")
    p.add_argument("--at", type=float, default=0.6)
    p.add_argument("--phone", action="store_true")
    a = p.parse_args()
    ep = json.loads((ROOT / "src" / "episodes" / f"{a.episode}.json").read_text(encoding="utf-8"))
    v2 = ep.get("style") == "chokotto"
    lead, tail = (0, 0.05) if v2 else (2, 0.25) if ep.get("style") == "sukatto" else (6, 0.8)
    t, frames = 0, []
    last = len(ep["slides"]) - 1
    for i, s in enumerate(ep["slides"]):
        w = ROOT / "public" / "voice" / ep["id"] / f"{i:03d}.wav"
        sec = s["seconds"]
        if w.exists():
            with wave.open(str(w)) as f:
                vs = f.getnframes() / f.getframerate()
            sec = (vs + (0 if i == last else tail) + s.get("hold", 0)) if v2 else max(sec, vs + tail)
        fps = ep.get("fps", 30)  # 60fps の話はフレーム番号も 60fps で数える
        n = lead + (round(sec * fps) if v2 and i == last else math.ceil(sec * fps))
        if v2:
            # v2/v3 の決まり：字幕は 1 表示 16 字以内
            chars = len(s["text"].replace("\n", "").replace("**", ""))
            if chars > 18:
                print(f"  ！#{i} 字幕が {chars} 字（18 字以内に）: {s['text']!r}")
        frames.append(t + int(n * a.at))
        t += n
    T = t / ep.get("fps", 30)
    print(f"全体 {T:.1f} 秒・{len(frames)} カット")
    if v2:
        ses = sum(len(x["se"]) if isinstance(x.get("se"), list) else (1 if x.get("se") else 0) for x in ep["slides"])
        chars = sum(len(x.get("speech", x["text"]).replace("、", "").replace("。", "").replace("\n", "")) for x in ep["slides"])
        print(f"効果音 {ses} 個（10 個以上）・読み上げ {chars} 字 ＝ {chars / T:.1f} 字/秒・カット {len(frames) / T:.2f} 個/秒")
    tmp = ROOT / ".stills" / ep["id"]
    shutil.rmtree(tmp, ignore_errors=True)
    tmp.mkdir(parents=True)
    (tmp / "frames.json").write_text(json.dumps(frames))
    subprocess.run(["node", str(ROOT / "scripts" / "render_stills.mjs"), ep["id"], str(tmp / "frames.json"), str(tmp), "0.3"], check=True, cwd=ROOT)
    ims = [Image.open(tmp / f"f{f:06d}.png") for f in frames]
    out_dir = ROOT / "out"
    out_dir.mkdir(exist_ok=True)
    for width, name in [(324, "sheet")] + ([(270, "sheet-phone")] if a.phone else []):
        h = round(width * 1920 / 1080)
        cols = 5
        rows = math.ceil(len(ims) / cols)
        sheet = Image.new("RGB", (cols * width, rows * (h + 24)), "white")
        d = ImageDraw.Draw(sheet)
        for k, im in enumerate(ims):
            x, y = (k % cols) * width, (k // cols) * (h + 24)
            sheet.paste(im.resize((width, h)), (x, y + 24))
            d.text((x + 6, y + 4), f"#{k}", fill="black")
        path = out_dir / f"{ep['id']}-{name}.png"
        sheet.save(path)
        print(path)


if __name__ == "__main__":
    main()
