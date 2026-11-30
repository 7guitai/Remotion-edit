"""書き出した動画を、共有用にまとめる（毎回この形で渡す）。

1. 音量を -14 LUFS にそろえる
2. 1080p（または元の解像度）のまま圧縮（H.264・CRF 28・文字がくっきり残る設定）
3. もっと軽い 720p 版（スマホ確認用）
4. 圧縮した動画＋サムネイル＋概要欄を zip 1つにまとめる

使い方:
  npx remotion render <コンポジションID> out/raw.mp4
  python3 scripts/package_video.py <コンポジションID> out/raw.mp4 [--thumb out/<ID>-thumb.png] [--desc src/shorts/<id>/description.txt]

出力（out/）:
  <ID>_一式.zip      … <ID>_1080p.mp4（縦なら <ID>_1080x1920.mp4）＋サムネイル＋概要欄.txt
  <ID>_720p.mp4      … 軽い確認用
"""

import argparse
import json
import subprocess
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "out"


def run(*args: str) -> None:
    subprocess.run(["ffmpeg", "-v", "error", "-y", *args], check=True)


def size(path: Path) -> tuple[int, int]:
    r = subprocess.run(
        ["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height", "-of", "json", str(path)],
        capture_output=True,
        text=True,
        check=True,
    )
    s = json.loads(r.stdout)["streams"][0]
    return s["width"], s["height"]


def mb(p: Path) -> str:
    return f"{p.stat().st_size / 1e6:.0f}MB"


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("comp_id")
    ap.add_argument("raw")
    ap.add_argument("--thumb")
    ap.add_argument("--desc")
    args = ap.parse_args()

    raw = Path(args.raw)
    cid = args.comp_id
    w, h = size(raw)
    vertical = h > w
    main_name = f"{cid}_{'1080x1920' if vertical else '1080p'}.mp4"
    main_path = OUT / main_name
    light_path = OUT / f"{cid}_720p.mp4"

    # 1+2. 音量をそろえつつ圧縮（図や文字が多い動画なので stillimage チューニング）
    common = ["-c:v", "libx264", "-preset", "slow", "-pix_fmt", "yuv420p", "-movflags", "+faststart",
              "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-c:a", "aac", "-b:a", "128k", "-ar", "48000"]
    run("-i", str(raw), "-crf", "28", "-tune", "stillimage", *common, str(main_path))
    # 3. 720p 版
    scale = "scale=720:1280" if vertical else "scale=1280:720"
    run("-i", str(raw), "-vf", scale, "-crf", "26", *common, str(light_path))

    # 4. zip（動画は圧縮済みなので無圧縮で格納）
    zip_path = OUT / f"{cid}_一式.zip"
    with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_STORED) as z:
        z.write(main_path, main_name)
        if args.thumb and Path(args.thumb).exists():
            z.write(args.thumb, f"{cid}_サムネイル{Path(args.thumb).suffix}")
        if args.desc and Path(args.desc).exists():
            z.write(args.desc, f"{cid}_概要欄.txt")
    print(f"{zip_path.relative_to(ROOT)}  {mb(zip_path)}（動画 {mb(main_path)}）")
    print(f"{light_path.relative_to(ROOT)}  {mb(light_path)}")


if __name__ == "__main__":
    main()
