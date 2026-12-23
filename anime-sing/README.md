# anime-sing — コードだけで描く、歌う女の子と黒猫（縦動画・約41秒）

画像も動画素材も使わず、絵はすべて Canvas の JavaScript、曲と効果音は numpy、声と歌は VOICEVOX で作る。キャラと曲はオリジナル。

```bash
bash ../chokotto/tools/voicevox.sh   # VOICEVOX を起動
python3 make_audio.py                # out/audio.wav と out/timeline.js（口パクと進行の時刻）
node render.cjs still 1.2 12.8 24.6  # 静止画で確認
node render.cjs                      # out/anime-sing.mp4（1080x1920 60fps、4コアで約5分）
```

`index.html` をブラウザで開いてクリックすると、そのまま再生できる。

| ファイル | 中身 |
|---|---|
| `make_audio.py` | セリフ、歌詞と楽譜（`VERSE` `OUTRO`）、伴奏、進行 |
| `main.js` | 演技の時刻表（`K` と `LH`）、カメラ、ピント、合成 |
| `girl.js` / `cat.js` / `bg.js` | 女の子 / 黒猫 / 屋上と街（3D投影） |
| `lib.js` | 曲線や線の道具 |

投稿するときのクレジット: `VOICEVOX:春日部つむぎ` `VOICEVOX:猫使ビィ`（歌の譜面の解釈に `VOICEVOX:波音リツ`）。
