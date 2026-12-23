# ばあちゃんの間違い電話（ちょこっと日和ショート）

canvas の `draw(t)` で描く縦動画。画像・フォント・音源はリポジトリに入れていない（`/mnt/project-files/chokotto/`）。

1. `prep.py` いらすとやの切り抜きと口パク用の画像を作る
2. `voice.py` VOICEVOX(:50021) で声と `lines.js` を作る
3. `node shot.cjs shots cuts` 全カットを静止画で確認
4. `all.sh` 音をミックスして書き出す（約2分）
5. `node thumb.cjs` サムネ
