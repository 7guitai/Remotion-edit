#!/usr/bin/env python3
"""YouTube Data API v3 で動画＋サムネイルを直接アップロードするスクリプト（60分長尺レジューム対応）。

使い方:
    # 非公開でアップロード（デフォルト・安全）
    python3 scripts/upload_youtube.py --meta out/<id>/<id>.meta.json

    # 予約投稿（JST指定）
    python3 scripts/upload_youtube.py --meta out/<id>/<id>.meta.json --publish-at "2026-12-10T21:00:00+09:00"

    # 限定公開でアップロード
    python3 scripts/upload_youtube.py --meta out/<id>/<id>.meta.json --privacy unlisted
"""
import argparse
import json
import sys
from pathlib import Path

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload

ROOT = Path(__file__).resolve().parent.parent
SCOPES = ["https://www.googleapis.com/auth/youtube.upload"]


def get_youtube_service(secret_path: Path, token_path: Path):
    creds = None
    if token_path.exists():
        creds = Credentials.from_authorized_user_file(str(token_path), SCOPES)
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            if not secret_path.exists():
                sys.exit(
                    f"[ERROR] {secret_path} が見つかりません。\n"
                    "SETUP.md の手順で Google Cloud Console から OAuth デスクトップクライアント JSON を取得し、\n"
                    "client_secret.json としてリポジトリ直下に配置してください。"
                )
            flow = InstalledAppFlow.from_client_secrets_file(str(secret_path), SCOPES)
            creds = flow.run_local_server(port=0)
        token_path.write_text(creds.to_json(), encoding="utf-8")
    return build("youtube", "v3", credentials=creds)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--meta", required=True, help="Path to out/<id>/<id>.meta.json")
    parser.add_argument("--privacy", choices=["private", "unlisted", "public"], default=None)
    parser.add_argument("--publish-at", default=None, help="ISO 8601 scheduled time (e.g. 2026-12-10T21:00:00+09:00)")
    parser.add_argument("--client-secret", default=str(ROOT / "client_secret.json"))
    parser.add_argument("--token", default=str(ROOT / "token.json"))
    args = parser.parse_args()

    meta_path = Path(args.meta).resolve()
    meta = json.loads(meta_path.read_text(encoding="utf-8"))
    mp4_path = Path(meta["mp4Path"])
    thumb_path = Path(meta.get("thumbnailPath", ""))

    if not mp4_path.exists():
        sys.exit(f"[ERROR] MP4が見つかりません: {mp4_path}")

    privacy = args.privacy or meta.get("privacyStatus", "private")
    status_body = {
        "privacyStatus": "private" if args.publish_at else privacy,
        "selfDeclaredMadeForKids": False,
    }
    if args.publish_at:
        status_body["publishAt"] = args.publish_at

    body = {
        "snippet": {
            "title": meta["title"][:100],
            "description": meta["description"][:5000],
            "tags": [t.lstrip("#") for t in meta.get("hashtags", [])][:20],
            "categoryId": str(meta.get("categoryId", "22")),
            "defaultLanguage": "ja",
            "defaultAudioLanguage": "ja",
        },
        "status": status_body,
    }

    youtube = get_youtube_service(Path(args.client_secret), Path(args.token))
    print(f"[upload] starting resumable upload: {mp4_path.name} ({mp4_path.stat().st_size / (1024*1024):.1f} MB)")

    media = MediaFileUpload(str(mp4_path), mimetype="video/mp4", chunksize=8 * 1024 * 1024, resumable=True)
    request = youtube.videos().insert(part="snippet,status", body=body, media_body=media)

    response = None
    while response is None:
        status, response = request.next_chunk()
        if status:
            print(f"[upload] {int(status.progress() * 100)}%")

    video_id = response["id"]
    print(f"[upload] video uploaded! videoId={video_id}")
    print(f"  Watch  : https://youtu.be/{video_id}")
    print(f"  Studio : https://studio.youtube.com/video/{video_id}/edit")

    if thumb_path.exists():
        print(f"[thumb] uploading custom thumbnail: {thumb_path.name}")
        youtube.thumbnails().set(
            videoId=video_id,
            media_body=MediaFileUpload(str(thumb_path), mimetype="image/png"),
        ).execute()
        print("[thumb] thumbnail set!")


if __name__ == "__main__":
    main()
