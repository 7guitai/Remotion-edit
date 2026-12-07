# YouTube へのアップロード（YouTube Data API v3）

`yt.py` は requests だけで動くアップローダー。認証情報は `~/.config/yt-upload/` に置き、リポジトリには入れない。

## 最初の準備（Google Cloud、1回だけ）
1. https://console.cloud.google.com/ でプロジェクトを作る
2. 「API とサービス」→「ライブラリ」で **YouTube Data API v3** を有効にする
3. 「OAuth 同意画面」: User Type は外部、テストユーザーに自分の Google アカウントを追加
4. 「認証情報」→「OAuth クライアント ID」→ 種類 **デスクトップアプリ** → JSON をダウンロード
5. その JSON を `~/.config/yt-upload/client_secret.json` に置く

## 使い方
```bash
python3 yt.py auth                       # URL を開いて許可 → localhost の URL を貼る
python3 yt.py me                         # チャンネル確認
python3 yt.py upload ../galton --dry-run # 中身の確認
python3 yt.py upload ../galton           # 非公開でアップロード（サムネも設定）
python3 yt.py upload ../galton --publish-at 2026-12-06T18:00:00+09:00   # 予約公開
```
タイトルは `<proj>/description.md` の「タイトル案」の1番目（`--title 2` で2番目）、概要欄は「## 概要欄」以下、タグは最終行のハッシュタグから作る。結果は `<proj>/out/youtube.json`。

## 注意
- 監査前の API プロジェクトから上げた動画は **非公開に固定** される。公開は YouTube Studio で手動切り替え。
- OAuth 同意画面が「テスト」のままだとリフレッシュトークンは 7 日で切れる → `auth` し直し。
- サムネイル設定にはチャンネルの電話番号確認が必要。
- API の上限は 1 日 10,000 ユニット、アップロード 1 本 ≈ 1,600。
- クラウドのコンテナは使い終わると消えるので、新しいセッションでは client_secret.json を置いて `auth` をやり直す。
