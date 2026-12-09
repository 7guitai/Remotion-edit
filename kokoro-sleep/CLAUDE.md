# ちょこっと日和｜夜の心理学・脳科学 60分睡眠用動画 制作＆YouTube直接アップキット

このリポジトリは、YouTubeチャンネル「ちょこっと日和 / 心にしみる話」向けに、**約60分間の睡眠導入・聞き流し動画（1920x1080 / 30fps）**を制作し、サムネイル・目次付き概要欄とともに **YouTube Data API v3 で直接アップロード（非公開または予約投稿）** するための完結キットです。

## 制作の設計思想（ベンチマーク準拠）
- **参考モデル**: ひととき心理学のヒット睡眠導入構成（導入の安心許可 → 緩やかな心理学・脳科学の章立て → 後半にかけて話速と間をゆるめ、最後は音楽だけの余韻でフェードアウト）
- **画面設計**: 暗い寝室でも眩しくないミッドナイトトーン（Unsplash無料ライセンス写真＋暗色グラデーション＋しっぽり明朝・生成り色字幕＋左上チャンネル表記＋右上章バッジ＋下部極細プログレスバー）。**いらすとやは使用しない。**
- **音声設計**: VOICEVOX **青山龍星（speaker: 13）** を **0.90倍速 → 0.82倍速** へと後半に向けて少しずつ落とし、7500Hzローパスで耳当たりを柔らかくする。
- **BGM**: OpenTracks（旧DOVA-SYNDROME）の無料睡眠向け楽曲（デフォルト: 蒲鉾さちこ『Chill night,fall a sleep』ID: 21565）を薄く敷き、冒頭と最後の5分間は音楽だけの静かな時間にする。

## Claude Code の標準作業フロー（1本制作〜アップロードまで）

ユーザーからテーマ（または「おまかせ」）を受けたら、以下の順で実行する。

### Step 1: 60分台本 JSON の作成 (`episodes/<id>.json`)
- `<id>` は半角小文字英数字とハイフンのみ（例: `sleep-overthinking-night-01`）。
- `episodes/blueprint_60min_template.json` と `assets/photos_catalog.json` を参照して構成する。
- **尺の目安（約60分）**:
  - 冒頭タイトルカード: `6.5s`
  - はじめに（安心の許可・聴き方案内）: 4〜6セリフ（約45秒〜1分）
  - 本編: **14〜15章**（各章: 章タイトルカード `4.5s` ＋ ナレーション 16〜20セリフ ≒ 1章あたり約3.5分 × 15章 ≒ 約53分）
  - おわりに: 3〜4セリフ（約35秒）
  - 音楽だけの余韻 (`outro_music`): `300s`（5分間）
- **台本・VOICEVOX 厳守ルール**:
  1. `speech` をひらがなベタ書きにしない（OpenJTalkが助詞「は」を「ハ」と誤読するため、自然な漢字かな交じり＋句読点で書く）。誤読しやすい語のみ個別に開く（例: `一言` → `ひとこと`、`4時` → `よじ`）。
  2. 画面字幕 `text` は **1行あたり22〜28文字・最大2行**（`\n` で改行）に収め、画面端にはみ出さないようにする。
  3. 話速 `speed` と間 `hold` を後半ほど緩やかにする:
     - はじめに〜第4章: `speed: 0.89–0.90`, `hold: 1.5–1.7`
     - 第5章〜第10章: `speed: 0.86–0.88`, `hold: 1.7–1.9`
     - 第11章〜第15章: `speed: 0.83–0.85`, `hold: 1.9–2.3`
     - おわりに: `speed: 0.82–0.84`, `hold: 2.2–2.5`
  4. 説教臭い口調・専門用語の羅列・急なテンション変化は禁止。研究知見はやさしい日常の比喩に噛み砕く。
  5. 写真は `assets/photos_catalog.json` にある **Unsplash Free License** のみを使う（`plus.unsplash.com` は禁止）。章ごとに背景写真を切り替える。

### Step 2: 素材取得 & VOICEVOX 音声合成
```bash
python3 scripts/fetch_and_voice.py --script episodes/<id>.json
```
- ローカルで VOICEVOX アプリが起動していれば `http://127.0.0.1:50021` を自動優先（60分・約280セリフでも2〜3分で完了）。
- ローカル未起動時は `api.tts.quest` へ自動フォールバック（`--resume` 相当で既存WAVを自動スキップするため途中再開可能）。
- 完了後、`work/<id>/timings.json` に合計尺が出力される。55〜65分の範囲か確認する。

### Step 3: 動画・サムネイル・概要欄・確認シート生成
```bash
python3 scripts/build_sleep_video.py --script episodes/<id>.json
```
- 生成物（すべて `out/<id>/` に保存）:
  - `<id>.mp4`（1920x1080, 30fps, H.264 + AAC 128k, `+faststart`）
  - `<id>-thumbnail.png`（1920x1080 サムネイル）
  - `<id>-contact-sheet.png`（6場面の視覚チェックシート）
  - `<id>-description.txt`（実測タイムスタンプ付き目次＋クレジット＋免責＋ハッシュタグ）
  - `<id>.meta.json`（タイトル・概要欄・タグ・尺・ファイルパス一式）
- `--resume` 対応済み。途中停止しても再実行で未生成セグメントのみ続行する。

### Step 4: 視覚・再生チェック（アップロード前に必須）
1. `out/<id>/<id>-contact-sheet.png` と `out/<id>/<id>-thumbnail.png` を確認し、文字切れ・重なりがないか点検する。
2. `ffmpeg -v error -i out/<id>/<id>.mp4 -f null -` で破損がないことを確認する。

### Step 5: YouTube へ直接アップロード
初回のみ `client_secret.json` をリポジトリ直下に配置しておく（詳細は `SETUP.md`）。
```bash
# 非公開（デフォルト・安全）でアップロード＋サムネイル自動設定
python3 scripts/upload_youtube.py --meta out/<id>/<id>.meta.json

# 予約投稿する場合（例: 2026年12月10日 21:00 JST）
python3 scripts/upload_youtube.py --meta out/<id>/<id>.meta.json --publish-at "2026-12-10T21:00:00+09:00"
```
- 完了後、YouTube Studio URL と視聴URLが出力される。

## テスト実行（3分で動作確認）
まずは付属の3分サンプルで一連の動作（音声→動画→サムネイル→必要なら非公開アップ）を確認できる:
```bash
python3 scripts/fetch_and_voice.py --script episodes/sample_3min_test.json
python3 scripts/build_sleep_video.py --script episodes/sample_3min_test.json
```
