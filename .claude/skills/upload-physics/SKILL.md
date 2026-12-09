---
name: upload-physics
description: 物理エンジンチャンネル（今から雑学チャンネル / zatsugaku / UCwPKeY7iZtT6VY32O0HGEew）へ、physics-lab で作った動画をYouTubeにアップロード・予約投稿・サムネイル設定し、投稿済み動画の一覧を確認する。「物理エンジンのチャンネルにアップして」「今から雑学チャンネルに投稿して」と言われたときに使う。クラウドのセッションでも動く。
---

# 物理エンジンチャンネルへの投稿

アップローダー: `physics-lab/scripts/upload-youtube.ts`（依存なし、`npm run upload` で実行）

## 前提
- 環境変数 `YT_CLIENT_ID` / `YT_CLIENT_SECRET`（全チャンネル共通）と、投稿先のリフレッシュトークンが設定済みであること（クラウド環境の設定で登録）。値を表示・コミット・ログ出力しないこと。このリポジトリは公開。
- ネットワークで `oauth2.googleapis.com` と `www.googleapis.com` に届くこと。届かない場合は環境の許可ホストに追加を提案する。
- 未設定ならユーザーに伝えて止まる。

## 投稿先チャンネル（`--channel=<key>`、省略時は zatsugaku）

| key | チャンネル | トークンの環境変数 |
|---|---|---|
| zatsugaku | 今から雑学チャンネル | `YT_REFRESH_TOKEN` |
| math | 直感が裏切る数学 | `YT_REFRESH_TOKEN_MATH` |
| chokotto | ちょこっと日和 | `YT_REFRESH_TOKEN_CHOKOTTO` |
| zundamon | ずんだもんのAIノート | `YT_REFRESH_TOKEN_ZUNDAMON` |

スクリプトは投稿前にチャンネルIDを照合し、違えば止まる。

## コマンド（`physics-lab/` で実行）

```bash
cd physics-lab && npm install   # 初回のみ

# 一覧
npm run upload -- --list
npm run upload -- --channel=zundamon --list

# 非公開でアップ（既定）
npm run upload -- --video=out/last-ball-standing-42.mp4 --title="タイトル #Shorts" --description="概要欄"

# 予約投稿（JST可）
npm run upload -- --video=out/x.mp4 --title="タイトル #Shorts" --publish-at=2026-12-08T18:00:00+09:00

# すぐ公開
npm run upload -- --video=out/x.mp4 --title="タイトル #Shorts" --privacy=public
```

オプション: `--desc-file=<txt>`（1行目タイトル、残り概要欄）、`--tags=a,b`、`--thumb=<jpg|png>`、`--thumb-sec=1.5`（`-1` でサムネ設定なし）、`--category-id=28`

## 運用ルール
- 「公開して」「すぐ公開」と明示されたときだけ `--privacy=public`。それ以外は非公開か `--publish-at`。
- 完了後、出力の `URL: https://youtube.com/shorts/<id>` と `THUMBNAIL_SET: OK` を確認してユーザーへ報告する。
- アップロードの前に同じタイトルの動画がないか `--list` で確かめ、二重投稿しない。
