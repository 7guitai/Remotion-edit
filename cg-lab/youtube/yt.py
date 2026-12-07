#!/usr/bin/env python3
"""YouTube Data API v3 で動画をアップロードする（追加ライブラリ不要、requests だけ）。

認証情報はリポジトリの外 ~/.config/yt-upload/ に置く（コミットしない）:
  client_secret.json  Google Cloud で作った OAuth クライアント（デスクトップアプリ）
  token.json          `auth` で作られるリフレッシュトークン

使い方:
  python3 yt.py auth                 # URL を開いて許可 → 戻り先 URL（または code）を貼る
  python3 yt.py auth "<URL か code>"  # 貼り付けをコマンド引数で渡す場合
  python3 yt.py me                   # 接続先チャンネルの確認
  python3 yt.py upload ../galton     # <proj>/out/*-short.mp4 と description.md から投稿
      --title N      タイトル案の何番目を使うか（1始まり、既定 1）
      --privacy P    private / unlisted / public（既定 private）
      --publish-at   予約公開（ISO8601、例 2026-12-06T18:00:00+09:00。privacy は自動で private）
      --dry-run      送らずに中身だけ表示
"""
import argparse, glob, json, os, re, sys, time, urllib.parse
import requests

CFG = os.path.expanduser("~/.config/yt-upload")
SECRET, TOKEN = f"{CFG}/client_secret.json", f"{CFG}/token.json"
SCOPES = "https://www.googleapis.com/auth/youtube.upload https://www.googleapis.com/auth/youtube"
REDIRECT = "http://localhost"
API = "https://www.googleapis.com/youtube/v3"


def client():
    if not os.path.exists(SECRET):
        sys.exit(f"{SECRET} がありません（Google Cloud の OAuth クライアント JSON を置いてください）")
    d = json.load(open(SECRET))
    d = d.get("installed") or d.get("web") or d
    return d["client_id"], d["client_secret"]


def cmd_auth(a):
    cid, _ = client()
    url = "https://accounts.google.com/o/oauth2/v2/auth?" + urllib.parse.urlencode(dict(
        client_id=cid, redirect_uri=REDIRECT, response_type="code", scope=SCOPES,
        access_type="offline", prompt="consent"))
    pasted = a.code
    if not pasted:
        print("このURLをブラウザで開いて許可してください:\n\n" + url + "\n")
        print("許可後に開く localhost のページ（表示されなくてOK）のアドレスバーのURLを貼ってください:")
        pasted = input("> ").strip()
    code = urllib.parse.parse_qs(urllib.parse.urlparse(pasted).query).get("code", [pasted])[0]
    cid, cs = client()
    r = requests.post("https://oauth2.googleapis.com/token", data=dict(
        code=code, client_id=cid, client_secret=cs, redirect_uri=REDIRECT, grant_type="authorization_code"))
    if r.status_code != 200:
        print("URL:", url) if a.code else None
        sys.exit(f"token error {r.status_code}: {r.text}")
    tok = r.json()
    if "refresh_token" not in tok:
        sys.exit("refresh_token が返りませんでした。もう一度 auth してください。")
    os.makedirs(CFG, exist_ok=True)
    json.dump({"refresh_token": tok["refresh_token"]}, open(TOKEN, "w"))
    os.chmod(TOKEN, 0o600)
    print("saved", TOKEN)


def access_token():
    if not os.path.exists(TOKEN):
        sys.exit("まだ認証していません: python3 yt.py auth")
    cid, cs = client()
    r = requests.post("https://oauth2.googleapis.com/token", data=dict(
        refresh_token=json.load(open(TOKEN))["refresh_token"], client_id=cid, client_secret=cs,
        grant_type="refresh_token"))
    if r.status_code != 200:
        sys.exit(f"refresh error {r.status_code}: {r.text}（期限切れなら auth し直し）")
    return r.json()["access_token"]


def cmd_me(a):
    h = {"Authorization": "Bearer " + access_token()}
    r = requests.get(f"{API}/channels", params=dict(part="snippet,statistics", mine="true"), headers=h)
    r.raise_for_status()
    for c in r.json().get("items", []):
        s = c["statistics"]
        print(f'{c["snippet"]["title"]}  id={c["id"]}  登録者={s.get("subscriberCount")}  動画={s.get("videoCount")}')


def parse_description(path, idx):
    md = open(path, encoding="utf-8").read()
    head, body = re.split(r"^## (?:概要欄|Description)\s*$", md, maxsplit=1, flags=re.M)
    titles = re.findall(r"^- (.+)$", head, re.M)
    title = titles[idx - 1].strip()
    body = body.strip()
    body = re.sub(r"^```\w*\n|\n```$", "", body).strip()
    tags = re.findall(r"#(\S+)", body.splitlines()[-1]) if body.splitlines()[-1].startswith("#") else []
    return title, body, [t for t in tags if t.lower() != "shorts"]


def cmd_upload(a):
    proj = os.path.abspath(a.project)
    video = a.video or (sorted(glob.glob(f"{proj}/out/*-short.mp4")) or [None])[0]
    thumb = a.thumb or (sorted(glob.glob(f"{proj}/out/*-thumbnail.jpg")) or [None])[0]
    title, body, tags = parse_description(f"{proj}/description.md", a.title)
    if len(title) > 100:
        sys.exit(f"タイトルが100文字を超えています: {len(title)}")
    status = {"privacyStatus": a.privacy, "selfDeclaredMadeForKids": False}
    if a.publish_at:
        status.update(privacyStatus="private", publishAt=a.publish_at)
    meta = {"snippet": {"title": title, "description": body, "tags": tags,
                        "categoryId": a.category, "defaultLanguage": "ja", "defaultAudioLanguage": "ja"},
            "status": status}
    print("video:", video, f"({os.path.getsize(video)/1e6:.1f} MB)")
    print("thumb:", thumb)
    print(json.dumps(meta, ensure_ascii=False, indent=2))
    if a.dry_run:
        return
    h = {"Authorization": "Bearer " + access_token()}
    size = os.path.getsize(video)
    r = requests.post("https://www.googleapis.com/upload/youtube/v3/videos",
                      params=dict(uploadType="resumable", part="snippet,status"),
                      headers={**h, "Content-Type": "application/json; charset=UTF-8",
                               "X-Upload-Content-Type": "video/mp4", "X-Upload-Content-Length": str(size)},
                      data=json.dumps(meta).encode())
    if r.status_code != 200:
        sys.exit(f"init error {r.status_code}: {r.text}")
    loc, CH, off = r.headers["Location"], 8 * 1024 * 1024, 0
    with open(video, "rb") as f:
        while True:
            f.seek(off)
            chunk = f.read(CH)
            end = off + len(chunk) - 1
            for attempt in range(5):
                try:
                    r = requests.put(loc, headers={**h, "Content-Range": f"bytes {off}-{end}/{size}"}, data=chunk, timeout=300)
                    break
                except requests.RequestException as e:
                    print("retry", e); time.sleep(2 ** attempt)
            if r.status_code in (200, 201):
                vid = r.json()["id"]; break
            if r.status_code != 308:
                sys.exit(f"upload error {r.status_code}: {r.text}")
            rng = r.headers.get("Range")
            off = int(rng.split("-")[1]) + 1 if rng else 0
            print(f"  {off/size*100:5.1f}%", flush=True)
    print("uploaded: https://youtu.be/" + vid)
    if thumb:
        r = requests.post("https://www.googleapis.com/upload/youtube/v3/thumbnails/set",
                          params=dict(videoId=vid), headers={**h, "Content-Type": "image/jpeg"},
                          data=open(thumb, "rb").read())
        print("thumbnail:", "ok" if r.status_code == 200 else f"{r.status_code} {r.text[:300]}")
    json.dump({"id": vid, "url": "https://youtu.be/" + vid, "title": title, "privacy": status["privacyStatus"],
               "publishAt": a.publish_at}, open(f"{proj}/out/youtube.json", "w"), ensure_ascii=False, indent=2)


def main():
    p = argparse.ArgumentParser()
    sp = p.add_subparsers(dest="cmd", required=True)
    s = sp.add_parser("auth"); s.add_argument("code", nargs="?"); s.set_defaults(f=cmd_auth)
    s = sp.add_parser("me"); s.set_defaults(f=cmd_me)
    s = sp.add_parser("upload"); s.add_argument("project")
    s.add_argument("--title", type=int, default=1)
    s.add_argument("--privacy", default="private", choices=["private", "unlisted", "public"])
    s.add_argument("--publish-at"); s.add_argument("--category", default="28")  # 28 = 科学と技術
    s.add_argument("--video"); s.add_argument("--thumb"); s.add_argument("--dry-run", action="store_true")
    s.set_defaults(f=cmd_upload)
    a = p.parse_args(); a.f(a)


if __name__ == "__main__":
    main()
