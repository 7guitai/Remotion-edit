"""チャンネル画像（アイコン・バナー・サムネイル）の仕上げ用に、立ち絵を透過 PNG で書き出す。

GPT に作ってもらった背景の上に重ねる用（GPT にキャラクターを描かせないため）。
public/shorts/common/chars/ のパーツ（scripts/export_psd_parts.py で作成）を重ねて、
out/characters/ に「全身」と「顔アップ（正方形）」を表情ごとに保存する。

使い方: python3 scripts/export_character_pngs.py
※ 立ち絵は坂本アヒルさんの素材。自分のチャンネルの画像づくりにだけ使い、配布しない。
"""

import json
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
COMMON = ROOT / "src" / "shorts" / "common"
CHARS = ROOT / "public" / "shorts" / "common" / "chars"
OUT = ROOT / "out" / "characters"
NAMES = {"zundamon": "ずんだもん", "metan": "四国めたん"}
FACE = {"normal": "ふつう", "explain": "説明", "happy": "うれしい", "think": "考える"}


def main() -> None:
    characters = json.loads((COMMON / "characters.json").read_text(encoding="utf-8"))
    parts = json.loads((COMMON / "parts.json").read_text(encoding="utf-8"))
    OUT.mkdir(parents=True, exist_ok=True)
    for cid, ch in characters.items():
        psd = ch["psd"]
        files = parts[cid]["files"]
        for face_id, face in psd["faces"].items():
            stack = psd["base"] + face["arms"] + psd["under"] + [psd["mouth"]["closed"]] + face["eyes"] + [face["brow"]] + psd["top"]
            img = None
            for layer in stack:
                part = Image.open(CHARS / cid / files[layer]).convert("RGBA")
                img = part if img is None else Image.alpha_composite(img, part)
            box = img.getbbox()
            img = img.crop(box)
            name = f"{NAMES[cid]}_{FACE.get(face_id, face_id)}"
            img.save(OUT / f"{name}_全身.png")
            # 顔アップ：目の位置を中心にした正方形（切り抜き後の座標に直す）
            eye_x = parts[cid]["eyeX"] - box[0]
            eye_y = parts[cid]["eyeY"] - box[1]
            side = int(img.width * 0.62)
            left = int(max(0, min(img.width - side, eye_x - side / 2)))
            top = int(max(0, eye_y - side * 0.56))
            face_img = img.crop((left, top, left + side, top + side)).resize((800, 800), Image.LANCZOS)
            face_img.save(OUT / f"{name}_顔アップ.png")
            print("saved", name)


if __name__ == "__main__":
    main()
