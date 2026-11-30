# Remotion 汎用演出プリセット仕様（ye7ufNgKvhE 抽出）

既存リポジトリの `src/reference-presets/` 等へ独立モジュールとして追加することを想定した仕様です。全コンポーネントは **秒またはミリ秒（`ms`）指定** を受け取り、内部で `fps` から整数フレームへ変換して 30fps / 60fps 非依存で動作させてください。

## 1. `SunburstRotatingBg`
- **役割**: 動画全編で背景に敷く回転サンバースト（集中線）
- **Props**:
  - `rayCount?: number`（既定 `24`）
  - `colorA?: string`（既定 `#F7931E`）
  - `colorB?: string`（既定 `#FFD046`）
  - `degPerSec?: number`（既定 `6`）
- **実装ヒント**: SVG の扇形（または CSS `repeating-conic-gradient` を十分大きな正方形ラッパーに適用）を `rotate(${(frame / fps) * degPerSec}deg)` で回転。

## 2. `CenterPhotoFrame` + `PhotoCaptionPill`
- **役割**: 画面中央に配置する画像枠と、下端中央の任意ラベル帯
- **Props**:
  - `src: string`（許諾済み素材のみ）
  - `caption?: string`
  - `aspectRatio?: "1:1" | "4:3"`
- **配置目安（1080×1920）**: `top: 26%`, `width: 90%`, `height: 39%`, `objectFit: "cover"`。`caption` 指定時は下端中央に白塗り・黒枠（3px）・赤太字のラベル帯を重ねる。

## 3. `FramedCard`（スライドイン対応）
- **役割**: 白背景・太黒枠の矩形テロップカード
- **Props**:
  - `text: string`
  - `role: "speakerA" | "speakerB" | "narrator" | "tsukkomi" | "sceneLabel"`
  - `enterFrom?: "left" | "none"`（既定 `"left"`）
  - `enterDurationMs?: number`（既定 `220`）
  - `fontScale?: number`（既定 `1.0`、最終オチは `1.25`）
- **役割別カラーマップ**:
  - `speakerA`: `#C81E1E`
  - `speakerB`: `#0B57D0`
  - `narrator`: `#0F7B3F`
  - `tsukkomi`: `#B45309`
  - `sceneLabel`: `#111111`
- **アニメーション**: `interpolate(frame, [0, Math.round(enterDurationMs / 1000 * fps)], [-480, 0], { extrapolateRight: "clamp", easing: Easing.out(Easing.cubic) })`。

## 4. `TsukkomiStack`
- **役割**: 1カット内の後半で、下部エリアに最大3段のツッコミカードを時間差で積み上げる
- **Props**:
  - `items: Array<{ text: string; role: Role; delayMs: number }>`
  - `gapPx?: number`（既定 `8`）
- **Safe Area 制約**: 下端から最低 `15%`（1920px なら `288px`）以上を空け、YouTube Shorts の下部 UI と重ならないようにする。

## 5. テスト観点（実装時チェック）
- 30fps / 60fps で開始・中間・終了フレームの秒数一致を確認
- `items` が 1段・2段・3段のケースで画面外はみ出し・重なりがないこと
- 素材パス欠損時に黙って黒画面にせず明示エラーまたはフォールバック表示を出すこと
