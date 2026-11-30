# 参考動画の演出分析・再利用・品質検査

導入キット（video_reference_claude_kit v1.0, 2026-11-29）をこのリポジトリに統合したもの。

| 場所 | 内容 |
|---|---|
| `.claude/skills/<name>/SKILL.md` | プロジェクト Skill 15 種（`/video-analysis`、`/scene-detection` など） |
| `docs/video-reference/00-start-here.md`〜`06-sources.md` | 導入指示・要件・実装計画・分析手法・品質ゲート・運用・資料 |
| `docs/video-reference/examples/` | 架空の分析例（schema 適合）、制作指示例、デモ用の独自台本 |
| `schemas/video-analysis.schema.json` | 分析 JSON の Schema（v1.0.0） |
| `scripts/video_reference/` | 分析 CLI・検証・plan 変換・review・テスト（[README](../../scripts/video_reference/README.md)） |
| `src/reference-presets/` | Remotion の演出部品（MotionLayer=zoom/pan/shake、EnterExit、Subtitle、TitleBand、EmotionMark、秒→フレーム変換） |
| `src/reference-presets/demo/` | デモ Composition `reference-demo`（CSS 図形と独自台本のみ）と plan |
| `references/library/` | 一般化した演出プリセットの記録場所 |
| `artifacts/video-reference/` | 実行成果物（Git 管理外） |

## 既存構成との関係

- 既存のエピソード（`src/episodes/*.json`、1920x1080 解説動画）と `physics-lab/` には変更なし。`src/Root.tsx` に `reference-demo` を**追加登録**しただけ。
- 分析 JSON は既存 episode schema に直接書き込まない。`plan` で独立した plan JSON に変換し、デモはそれだけを読む。
- 既存に CI・CLAUDE.md・既存 Skill はなかった。投稿・公開の仕組みには接続していない。

## 実装していないもの

- OCR / ASR / layout bbox / ストーリー構造の自動抽出（Skill の手順で人が記録。将来 faster-whisper・PaddleOCR を任意依存で追加する余地）
- Remotion 公式 Agent Skills（`npx remotion skills add`）の導入: 外部取得のため未実施。必要なら Remotion 4.0.529 との互換を確認のうえ別途導入
- 非公式の外部 Skill（06-sources.md 記載）: 未監査・未導入
- 音声付きデモ・VOICEVOX 連携、既存エピソード形式へのアダプタ

## 参考動画 ye7ufNgKvhE（Gemini 分析キット）からの制作

- 分析キット: `docs/video-reference/references/ye7ufNgKvhE/`（YouTube 1fps 観察ベースの推定。rights_status=unknown のため抽象構造のみ使用）
- プリセット: `src/reference-presets/shorts2ch/`（SunburstRotatingBg、FramedCard、TsukkomiStack、CenterPhotoFrame + PhotoCaptionPill、自作 SVG イラスト）
- 新作: Composition `tkg-short`（卵かけご飯・11 カット・約 54 秒）。`src/reference-presets/trend/`
  - 参考動画の実フレーム（YouTube 公開サムネイル、確認用のみ・非再利用）で採寸した型: 極太ゴシック（Noto Sans JP Black, OFL）の
    白カード＋太い黒枠＋右下の硬い影、`話者「台詞」` 形式、中央に実写写真、回転する集中線背景。上段カードは写真上端に接して上へ伸びる
  - 絵コンテ `tkg-short.json`（手書き）→ 音声合成で `tkg-short.timed.json`（生成物。カード表示 = 発話開始）
  - 写真: ぱくたそ 11 点（人物が写らない食材・道具・風景のみ。規約上、人物写真を「話者」に見立てる使い方はしない）。
    再配布禁止のため Git には含めず `npm run assets` で取得
  - 音声: VOICEVOX（玄野武宏=外国人/科学者 赤、ずんだもん=日本人 青、四国めたん=解説 緑・見出し、春日部つむぎ=ツッコミ 黄土）。読みは audio_query の kana で全文確認
  - BGM 甘茶の音楽工房「3時のおやつ」、効果音は FFmpeg で自作。仕上げは loudnorm 2 パスで -14 LUFS / -1.5 dBTP

### Docker で通し実行

```bash
docker compose up -d voicevox          # VOICEVOX エンジン（CPU）
docker compose run --rm render         # 素材取得 → 音声合成・タイミング決定 → レンダリング → 音量正規化 → 品質検査（tkg-short）
docker compose run --rm render bash docker/make-short.sh <id>   # 他の絵コンテ
# → out/<id>.mp4, artifacts/video-reference/review/<id>/quality-report.md
```

プロキシ配下でビルドする場合は Docker 標準のビルド引数 `HTTPS_PROXY` と、独自 CA を secret `extra_ca` で渡せる。

### 公開時に概要欄へ入れるクレジット

VOICEVOX:玄野武宏 / VOICEVOX:ずんだもん / VOICEVOX:四国めたん / VOICEVOX:春日部つむぎ / 写真: ぱくたそ（https://www.pakutaso.com、表記は任意）/ BGM: 甘茶の音楽工房「3時のおやつ」
（甘茶の音楽工房の曲を使った動画は Content ID に登録しない）
