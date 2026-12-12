"""ロングをちょこっと日和に予約投稿する（クラウド・環境変数のトークンを使う）。
  python3 scripts/long/upload_long.py <mp4> <title> <description.txt> <thumb.jpg> --at 2026-12-14T17:00
"""
import argparse, datetime as dt, json, os, urllib.parse, urllib.request
from pathlib import Path
JST = dt.timezone(dt.timedelta(hours=9))
def token():
    d = urllib.parse.urlencode({"client_id": os.environ["YT_CLIENT_ID"], "client_secret": os.environ["YT_CLIENT_SECRET"],
                                "refresh_token": os.environ["YT_REFRESH_TOKEN_CHOKOTTO"], "grant_type": "refresh_token"}).encode()
    return json.load(urllib.request.urlopen("https://oauth2.googleapis.com/token", d))["access_token"]
p = argparse.ArgumentParser(); p.add_argument("mp4"); p.add_argument("title"); p.add_argument("desc"); p.add_argument("thumb"); p.add_argument("--at", required=True); p.add_argument("--tags", default="")
a = p.parse_args()
tok = token()
when = dt.datetime.fromisoformat(a.at).replace(tzinfo=JST).astimezone(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
meta = {"snippet": {"title": a.title, "description": Path(a.desc).read_text(encoding="utf-8"), "categoryId": "22", "defaultLanguage": "ja",
                    "tags": [t for t in a.tags.split(",") if t]},
        "status": {"privacyStatus": "private", "publishAt": when, "selfDeclaredMadeForKids": False}}
size = Path(a.mp4).stat().st_size
req = urllib.request.Request("https://www.googleapis.com/upload/youtube/v3/videos?uploadType=resumable&part=snippet,status", data=json.dumps(meta).encode(), method="POST",
                             headers={"Authorization": "Bearer " + tok, "Content-Type": "application/json; charset=UTF-8", "X-Upload-Content-Length": str(size), "X-Upload-Content-Type": "video/mp4"})
loc = urllib.request.urlopen(req).headers["Location"]
with open(a.mp4, "rb") as f:
    r = urllib.request.urlopen(urllib.request.Request(loc, data=f.read(), method="PUT", headers={"Content-Type": "video/mp4", "Content-Length": str(size)}), timeout=3600)
vid = json.load(r)["id"]
print("uploaded", vid, "publishAt", when)
try:
    tq = urllib.request.Request(f"https://www.googleapis.com/upload/youtube/v3/thumbnails/set?videoId={vid}", data=Path(a.thumb).read_bytes(), method="POST", headers={"Authorization": "Bearer " + tok, "Content-Type": "image/jpeg"})
    urllib.request.urlopen(tq); print("thumb ok")
except Exception as e:
    print("thumb failed", e)
