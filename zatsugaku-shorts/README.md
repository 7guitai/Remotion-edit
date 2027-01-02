# 今から雑学 ショート（新しい作り）
1本1フォルダ。`script.txt` → `SP=1.25 python3 voice.py`（VOICEVOX :50021）→ `src/shots.js` → `node shot.cjs 270 out.jpg 秒,秒 列数` で確認 → `node render.cjs k 4 fr`（k=0..3 を同時に）→ `python3 mix.py` → `bash fin.sh`。
`npm i three@0.170`、`assets/`（noto.ttf = Noto Sans JP、dela.ttf = Dela Gothic One）と `bgm/a`、`bgm/c`（OpenTracks。曲名は description.txt）は別に置く。
