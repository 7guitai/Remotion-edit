# セットアップ手順（初回のみ・約3分）

## 1. 必須ツールの準備（Mac / Windows共通）
- **Python 3.10+**
- **FFmpeg / FFprobe**（Macなら `brew install ffmpeg`）
- Pythonライブラリ導入:
  ```bash
  pip3 install -r requirements.txt
  ```

## 2. VOICEVOX（60分本番を高速生成するため推奨）
- ローカルで [VOICEVOX](https://voicevox.hiroshiba.jp/) を起動しておくと、スクリプトが自動で `http://127.0.0.1:50021` を使い、60分（約280セリフ）を2〜3分で一気に合成します。
- VOICEVOXを起動していない場合は自動的に Web API (`api.tts.quest`) にフォールバックしますが、レート制限で時間がかかるため、60分本番ではローカルVOICEVOX起動を強くおすすめします。

## 3. YouTube Data API v3（直接アップロード用・初回のみ）
1. [Google Cloud Console](https://console.cloud.google.com/) でプロジェクトを作成し、**YouTube Data API v3** を有効化します。
2. 「OAuth 同意画面」でテストユーザーに自分のGoogleアカウントを追加します。
3. 「認証情報」→「OAuth クライアント ID」→ アプリケーションの種類「デスクトップ アプリ」を作成し、JSONをダウンロードします。
4. ダウンロードしたファイルを **`client_secret.json`** にリネームして、このキットのルートフォルダ（`CLAUDE.md` と同じ場所）に置きます。
5. 初回の `upload_youtube.py` 実行時だけブラウザで認証画面が開き、`token.json` が保存されます（2回目以降は完全自動）。
   ※すでにZenbook等でYouTube用の `client_secret.json` / `token.json` をお持ちなら、それをそのままコピーしても動きます。
