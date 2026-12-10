"""完成した v2 ショートを YouTube（ちょこっと日和）に予約投稿する（標準ライブラリだけ）。

  python3 scripts/upload_youtube.py <id>              # 次の空いている毎日 19:00（日本時間）に予約
  python3 scripts/upload_youtube.py <id> --at 2026-12-11T19:00
  python3 scripts/upload_youtube.py --list            # 予約・投稿済みの一覧（out/uploads.json）

動画は out/<id>-share.mp4、タイトルはエピソードの title、概要欄は out/<id>-description.txt。
認証は ~/.config/yt-upload（client_secret.json と tokens/<チャンネルID>.json の refresh_token）。秘密の値は表示しない。
同じ id は二度上げない（out/uploads.json に記録）。予約中は「非公開」で、publishAt に公開される。
"""
import argparse
import datetime as dt
import json
import sys
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CFG = Path.home() / ".config" / "yt-upload"
CHANNEL = "UCIx-AuvNuqnkS3Ke4uGIW8Q"  # ちょこっと日和
LOG = ROOT / "out" / "uploads.json"
JST = dt.timezone(dt.timedelta(hours=9))
SLOT_HOUR = 19


def token() -> str:
    raw = json.loads((CFG / "client_secret.json").read_text())
    c = raw.get("installed") or raw.get("web")
    t = json.loads((CFG / "tokens" / f"{CHANNEL}.json").read_text())
    assert t.get("channel_id", CHANNEL) == CHANNEL
    data = urllib.parse.urlencode({"client_id": c["client_id"], "client_secret": c["client_secret"], "refresh_token": t["refresh_token"], "grant_type": "refresh_token"}).encode()
    with urllib.request.urlopen("https://oauth2.googleapis.com/token", data=data, timeout=60) as r:
        return json.load(r)["access_token"]


def log() -> list:
    return json.loads(LOG.read_text()) if LOG.exists() else []


def next_slot() -> dt.datetime:
    used = {e["publishAt"][:10] for e in log() if e.get("publishAt") and not e.get("unscheduled")}
    now = dt.datetime.now(JST)
    d = now.date()
    while True:
        t = dt.datetime(d.year, d.month, d.day, SLOT_HOUR, 0, tzinfo=JST)
        if t > now + dt.timedelta(minutes=30) and t.date().isoformat() not in used:
            return t
        d += dt.timedelta(days=1)


def upload(eid: str, at: dt.datetime) -> None:
    if any(e["id"] == eid and not e.get("unscheduled") for e in log()):
        sys.exit(f"もう上げてあります: {eid}")
    ep = json.loads((ROOT / "src" / "episodes" / f"{eid}.json").read_text(encoding="utf-8"))
    mp4 = ROOT / "out" / f"{eid}-share.mp4"
    desc = (ROOT / "out" / f"{eid}-description.txt").read_text(encoding="utf-8")
    title = ep["title"] if "#Shorts" in ep["title"] else ep["title"]
    body = {
        "snippet": {"title": title[:100], "description": desc, "tags": [h for h in ep.get("hashtags", []) if h != "Shorts"],
                    "categoryId": "24", "defaultLanguage": "ja", "defaultAudioLanguage": "ja"},
        "status": {"privacyStatus": "private", "publishAt": at.astimezone(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
                   "selfDeclaredMadeForKids": False},
    }
    tok = token()
    size = mp4.stat().st_size
    req = urllib.request.Request(
        "https://www.googleapis.com/upload/youtube/v3/videos?uploadType=resumable&part=snippet,status",
        data=json.dumps(body).encode(), method="POST",
        headers={"Authorization": f"Bearer {tok}", "Content-Type": "application/json; charset=UTF-8",
                 "X-Upload-Content-Type": "video/mp4", "X-Upload-Content-Length": str(size)})
    with urllib.request.urlopen(req, timeout=60) as r:
        loc = r.headers["Location"]
    put = urllib.request.Request(loc, data=mp4.read_bytes(), method="PUT", headers={"Authorization": f"Bearer {tok}", "Content-Type": "video/mp4"})
    with urllib.request.urlopen(put, timeout=900) as r:
        res = json.load(r)
    vid = res["id"]
    e = {"id": eid, "video": vid, "url": f"https://youtube.com/shorts/{vid}", "title": title, "publishAt": at.isoformat(), "uploadedAt": dt.datetime.now(JST).isoformat(timespec="seconds")}
    thumb = ROOT / "out" / f"{eid}-thumb.jpg"
    if thumb.exists():  # サムネ（顔のアップ以外のコマ）。チャンネルが未確認などで断られても動画はそのまま
        try:
            treq = urllib.request.Request(f"https://www.googleapis.com/upload/youtube/v3/thumbnails/set?videoId={vid}",
                                          data=thumb.read_bytes(), method="POST", headers={"Authorization": f"Bearer {tok}", "Content-Type": "image/jpeg"})
            with urllib.request.urlopen(treq, timeout=120):
                e["thumb"] = thumb.name
        except Exception as ex:  # noqa: BLE001
            e["thumbError"] = str(ex)[:120]
    LOG.write_text(json.dumps(log() + [e], ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(json.dumps(e, ensure_ascii=False))


def set_thumb(eid: str) -> None:
    """記録にある最新の動画のサムネを out/<id>-thumb.jpg に差し替える（scripts/make_thumb.py で作る）"""
    e = [x for x in log() if x["id"] == eid and not x.get("unscheduled")][-1]
    thumb = ROOT / "out" / f"{eid}-thumb.jpg"
    treq = urllib.request.Request(f"https://www.googleapis.com/upload/youtube/v3/thumbnails/set?videoId={e['video']}",
                                  data=thumb.read_bytes(), method="POST", headers={"Authorization": f"Bearer {token()}", "Content-Type": "image/jpeg"})
    with urllib.request.urlopen(treq, timeout=120) as r:
        r.read()
    print("サムネを差し替え:", e["url"])


def unschedule(eid: str) -> None:
    """予約を取り消して非公開のまま残す（動画は消さない）。作り直した版と差し替えるとき用。"""
    L = log()
    hits = [e for e in L if e["id"] == eid and not e.get("unscheduled")]
    if not hits:
        sys.exit(f"予約中の記録がありません: {eid}")
    tok = token()
    for e in hits:
        body = {"id": e["video"], "status": {"privacyStatus": "private", "selfDeclaredMadeForKids": False, "embeddable": True, "publicStatsViewable": True}}
        req = urllib.request.Request("https://www.googleapis.com/youtube/v3/videos?part=status", data=json.dumps(body).encode(), method="PUT",
                                     headers={"Authorization": f"Bearer {tok}", "Content-Type": "application/json; charset=UTF-8"})
        with urllib.request.urlopen(req, timeout=60) as r:
            st = json.load(r)["status"]
        if st.get("publishAt"):
            # PUT の返事は古い値のことがある。少し待って読み直す
            import time
            time.sleep(5)
            req = urllib.request.Request(f"https://www.googleapis.com/youtube/v3/videos?part=status&id={e['video']}", headers={"Authorization": f"Bearer {tok}"})
            with urllib.request.urlopen(req, timeout=60) as r:
                st = json.load(r)["items"][0]["status"]
        if st.get("publishAt"):
            sys.exit(f"予約が残っています: {e['video']} {st}")
        e["unscheduled"] = dt.datetime.now(JST).isoformat(timespec="seconds")
        print("予約を取り消し（非公開のまま）:", e["url"])
    LOG.write_text(json.dumps(L, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("id", nargs="?")
    p.add_argument("--at", help="日本時間 YYYY-MM-DDTHH:MM")
    p.add_argument("--list", action="store_true")
    p.add_argument("--unschedule", action="store_true", help="予約を取り消す（非公開のまま残す・削除しない）")
    p.add_argument("--thumb", action="store_true", help="サムネだけ差し替える")
    a = p.parse_args()
    if a.thumb:
        set_thumb(a.id); sys.exit()
    if a.unschedule:
        unschedule(a.id); sys.exit()
    if a.list or not a.id:
        print(json.dumps(log(), ensure_ascii=False, indent=1))
    else:
        at = dt.datetime.fromisoformat(a.at).replace(tzinfo=JST) if a.at else next_slot()
        upload(a.id, at)
