"""いらすとやを探して、画像を public/story/ に保存する（検索ページは JS なので Blogger のフィードを使う）。

  python3 scripts/irasutoya.py search "おばあさん 表情"      # 題名・ページ・画像URLを一覧
  python3 scripts/irasutoya.py page https://www.irasutoya.com/2012/06/blog-post_27.html   # ページ内の画像をすべて表示
  python3 scripts/irasutoya.py get <画像URL> oba_smile.png   # /sNNN/ を /s1600/ にして大きい版で保存
  python3 scripts/irasutoya.py get <画像URL> trash.png --white   # 白い背景（jpg など）を透明にする

人物は「〇〇のイラスト『笑った顔・怒った顔・泣いた顔・笑顔』」「いろいろな表情の〇〇」など
**同じ人物の表情シリーズ**から取ること（AGENTS.md 4章）。
"""
import json
import re
import sys
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
UA = {"User-Agent": "Mozilla/5.0"}


def fetch(url: str) -> bytes:
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60) as r:
        return r.read()


def search(q: str, n: int = 25) -> None:
    url = f"https://www.irasutoya.com/feeds/posts/default?alt=json&max-results={n}&q={urllib.parse.quote(q)}"
    d = json.loads(fetch(url))
    for e in d["feed"].get("entry", []):
        link = next(l["href"] for l in e["link"] if l["rel"] == "alternate")
        imgs = re.findall(r'src="([^"]+)"', e["content"]["$t"])
        print(f"■ {e['title']['$t']}\n  {link}")
        for u in imgs:
            print("   ", u)


def page(url: str) -> None:
    h = fetch(url).decode("utf-8", "ignore")
    t = re.search(r"<title>(.*?)</title>", h, re.S)
    print(t.group(1).strip() if t else url)
    seen = set()
    for u in re.findall(r"https://blogger\.googleusercontent\.com/img/[^\"'\s]+?\.(?:png|jpg|jpeg)", h):
        key = re.sub(r"/s\d+/", "/", u)
        if key in seen or "banner" in u or "logo" in u or "icon" in u or "mushimegane" in u or "menu" in u:
            continue
        seen.add(key)
        print("  ", re.sub(r"/s\d+/", "/s1600/", u))


def get(url: str, name: str, white: bool) -> None:
    from PIL import Image
    import io

    big = re.sub(r"/s\d+/", "/s1600/", url)
    out = ROOT / "public" / "story" / name
    out.parent.mkdir(parents=True, exist_ok=True)
    im = Image.open(io.BytesIO(fetch(big)))
    if white:
        im = im.convert("RGBA")
        px = im.load()
        for y in range(im.height):
            for x in range(im.width):
                r, g, b, a = px[x, y]
                if r > 245 and g > 245 and b > 245:
                    px[x, y] = (255, 255, 255, 0)
    im.save(out)
    print(f"保存: {out.relative_to(ROOT)}  {im.size}")


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    if cmd == "search":
        search(sys.argv[2])
    elif cmd == "page":
        page(sys.argv[2])
    elif cmd == "get":
        get(sys.argv[2], sys.argv[3], "--white" in sys.argv)
    else:
        print(__doc__)
