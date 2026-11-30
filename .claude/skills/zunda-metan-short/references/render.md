# 書き出しと共有（毎回この形で渡す）

```bash
npx tsc --noEmit                                             # 型チェック
npx remotion still <ID> out/check.png --frame=300 --scale=0.4   # 静止画で確認
npx remotion render <ID> out/raw.mp4 --concurrency=4         # 書き出し
# サムネイルがあれば（frame 0 はまばたき中なので 10 などにする）
npx remotion still <ID>-thumb out/<ID>-thumb.png --frame=10
# 共有用にまとめる：音量 -14 LUFS・圧縮・720p 版・zip
python3 scripts/package_video.py <ID> out/raw.mp4 --thumb out/<ID>-thumb.png --desc src/shorts/<id>/description.txt
```

## ユーザーへの渡し方（決まり）

ユーザーから「毎回それで共有して」と指定あり。**書き出したら必ず次の2つを `SendUserFile`（display: attach）で送る**：

| ファイル | 中身 |
| --- | --- |
| `out/<ID>_一式.zip` | 圧縮した本番用の動画（横は 1080p、縦は 1080×1920）＋サムネイル＋概要欄.txt |
| `out/<ID>_720p.mp4` | 軽い確認用（スマホで見る用） |

- 元の書き出し（数百MB）はそのまま送らない。圧縮版は CRF 28 でも文字はくっきり残る（6分の横動画で約40MB）。
- 返事には、ファイルの中身とサイズの表と、ダウンロードのしかた（カードをタップ → 保存）を一言添える。
- 4 コアで 60 秒の縦が約 4〜5 分、6 分の横が約 30 分かかる。長いときはバックグラウンドで書き出す。
- 書き出した後、`ffmpeg -ss <秒> -i <動画> -frames:v 1` で数コマ取り出して最終確認する。
- `out/` は Git 対象外。
