# ちょこっと日和ショートの道具

作り方の本体は [SKILL.md](../.agents/skills/chokotto-short/SKILL.md)。ここはファイルの説明だけ。

| ファイル | 役割 |
| --- | --- |
| `new.sh <id>` | 見本を写して新しい動画のフォルダを作る |
| `upload.sh` | 一覧、非公開アップロード、公開予約（`YT_CLIENT_ID` `YT_CLIENT_SECRET` `YT_REFRESH_TOKEN_CHOKOTTO` を使う） |
| `tools/shared.sh` | フォントと効果音を `shared/` に集める |
| `tools/voicevox.sh` | VOICEVOX を入れて `:50021` で起動する（Docker不要） |
| `tools/get.py` `tools/bg.sh` `tools/bgm.py` | いらすとや、みんちりえ、OpenTracks から素材を取る |
| `tools/pack.py` `tools/shot.cjs` `tools/all.sh` | 画面の組み立て、カットの静止画、書き出し |
| `episodes/tsucho/` | 見本「父の通帳と、知らない女」。`assets.sh` → `prep.py` → `voice.py` → `all.sh` で最初から作り直せる |

素材と完成動画はコミットしない（`.gitignore` 済み）。環境の準備は `.agents/setup.sh`。
