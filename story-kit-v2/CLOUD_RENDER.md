# クラウド（VM）で書き出すときのメモ（2026-12-10）

このリポジトリは公開なので、次は入れていない。VM で書き出す前にそろえること。

- `public/story/` のいらすとやの絵（AGENTS.md「zip ごと公開・再配布しない」）。ここにあるのは画像生成 AI で作った `gen_*.png` だけ
- `public/bgm/`（OpenTracks の曲は再配布不可）→ `python3 scripts/download_bgm.py <id>`
- `public/se/`（効果音ラボ）・`public/voice/`（VOICEVOX で作り直す → `python3 scripts/generate_voice.py <id>`）

書き出し待ちの回（公開日・id）：

| 公開日 19:00 | id | 状態 |
|---|---|---|
| 12/11 | saigo-junban-chokotto-short | 主人公を kaku_m（紙に書く男性・からし色に塗り替え）・声 白上虎太郎 12 に作り直し。台本・声・静止画 OK。書き出し → 旧版（-isqPz5cGXs）を `upload_youtube.py saigo-junban-chokotto-short --unschedule` で予約解除してから新版を同じ枠へ |
| 12/12 | kinyo-kaere-chokotto-short | 主人公を pc_w（パソコンの女性・茶髪）に作り直し。静止画 OK。書き出し → 旧版（04UcXY69w6A）を予約解除して新版を同じ枠へ |
| 12/13 | yuhan-kiku-chokotto-short | Mac で書き出し済み（out/ にあり）。動画の再採点待ち |
| 12/14 | okuseki-chokotto-short | 台本 v3（Neon 6.6／Hydrogen 7.0 の指摘を反映）・声・静止画 OK。書き出し未完了 |

`DATE=YYYY-MM-DD bash scripts/render.sh <id>` → `verify_v2.py` → サムネ（cast.thumbAt 秒のコマ → out/<id>-thumb.jpg）→ `make_description.py` → `upload_youtube.py <id> --at YYYY-MM-DDT19:00`
