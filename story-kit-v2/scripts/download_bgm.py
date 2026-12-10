"""エピソードの bgm（OpenTracks の曲番号 opentracks）を public/bgm/<file> に取る。

  python3 scripts/download_bgm.py <id>
  python3 scripts/download_bgm.py --check 13494   # 作曲者の「利用条件有」を確認するだけ

OpenTracks（旧 DOVA-SYNDROME）の曲は再配布できないのでキットには入れていない。
"""
import argparse
import http.cookiejar
import json
import re
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
UA = [("User-Agent", "Mozilla/5.0")]


def opener():
    o = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(http.cookiejar.CookieJar()))
    o.addheaders = UA
    return o


def check(track_id: int) -> None:
    o = opener()
    html = o.open(f"https://opentracks.com/bgm/detail/{track_id}").read().decode()
    title = re.search(r"『(.+?)』", html)
    m = re.search(r'href="(/creator/detail/\d+)">([^<]+)<', html)
    print(f"曲：{title.group(1) if title else '?'}　作曲者：{m.group(2) if m else '?'}")
    if m:
        c = o.open("https://opentracks.com" + m.group(1)).read().decode()
        cond = re.sub(r"<[^>]+>", " ", c)
        i = cond.find("利用条件")
        print("作曲者ページ「利用条件」付近：", " ".join(cond[i:i + 120].split()) if i >= 0 else "（見つからない）")
        print("→「利用条件有」なら使わない")


def download(track_id: int, track: int, out: Path) -> None:
    page = f"https://opentracks.com/bgm/detail/{track_id}/download"
    o = opener()
    token = re.search(r'name="csrfmiddlewaretoken" value="([^"]+)"', o.open(page).read().decode()).group(1)
    data = urllib.parse.urlencode({"csrfmiddlewaretoken": token, "track": track}).encode()
    with o.open(urllib.request.Request(page, data=data, headers={"Referer": page})) as res:
        url = res.geturl()
    req = urllib.request.Request(url, headers=dict(UA))
    with urllib.request.urlopen(req) as res:
        out.write_bytes(res.read())


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("episode", nargs="?")
    p.add_argument("--check", type=int)
    a = p.parse_args()
    if a.check:
        check(a.check)
        return
    ep = json.loads((ROOT / "src" / "episodes" / f"{a.episode}.json").read_text(encoding="utf-8"))
    for b in [ep[k] for k in ("bgm", "bgm2", "bgm3") if ep.get(k)]:  # bgm2＝v2 の真相のあとの曲
        out = ROOT / "public" / "bgm" / b["file"]
        out.parent.mkdir(parents=True, exist_ok=True)
        if out.exists():
            print("あります:", out.relative_to(ROOT))
            continue
        download(b["opentracks"], b.get("track", 1), out)
        print(f"保存: {out.relative_to(ROOT)}  {b['credit']}「{b['title']}」")


if __name__ == "__main__":
    main()
