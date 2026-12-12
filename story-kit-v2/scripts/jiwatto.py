#!/usr/bin/env python3
"""エピソードを「jiwatto」型（参考：ジワっと）に組み直す。

- 上の帯は題だけの金文字 1 行（head one）、左上に小さく seriesLabel
- カメラ jiwatto（ハードカット・1 カット 1 回の等速ズーム・2 人はパン・怒りは揺れ）
- 人物は元画像の 1.15 倍までしか引き伸ばさない（ぼやけ防止）。srcW を書き込む
- 人物が出ないカット（物・背景だけ）には、話し手を手前に大きく足す
- 人物は下にそろえて大きく。物は左上に小さく

使い方: python3 scripts/jiwatto.py <episode-id> [--label 感動の名セリフ集]
（src/episodes/<id>.json を上書き。元に戻すときは git で）
"""
import argparse
import json
import re
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
STORY = ROOT / "public" / "story"
HEAD = 300
SCREEN_H = 1920
ZMAX = 1.15
EXPR = {"cry", "smile", "angry", "think", "surprise", "laugh", "neutral", "sad", "shock", "point"}
CHAR_RE = re.compile(r"^([a-z0-9]+(?:_[a-z0-9]+)*)_([a-z]+)\.png$")


def size(src):
    with Image.open(STORY / src) as im:
        return im.size


def char_of(src):
    src = src.removeprefix("hi/")
    if src.startswith("gen_"):
        return None
    m = CHAR_RE.match(src)
    if m and m.group(2) in EXPR:
        return m.group(1), m.group(2)
    return None


def hi(src):
    """AI で高解像度にした絵（public/story/hi/、scripts/upscale.py）があればそちらを使う"""
    src = src.removeprefix("hi/")
    return f"hi/{src}" if (STORY / "hi" / src).exists() else src


def place_char(l, w_max, x):
    l["src"] = hi(l["src"])
    iw, ih = size(l["src"])
    if l.get("keep"):  # 台本で決めた位置・大きさのまま（全身・引きの絵）
        l.update({"srcW": iw, "char": True})
        return l
    w = int(min(ZMAX * iw, w_max))
    h = w * ih / iw
    y = int(max(SCREEN_H - h * 0.95, HEAD + 240))
    l.update({"w": w, "x": x, "y": y, "srcW": iw, "char": True})
    return l


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("id")
    ap.add_argument("--label", default="感動の名セリフ集")
    a = ap.parse_args()
    p = ROOT / "src" / "episodes" / f"{a.id}.json"
    ep = json.loads(p.read_text())
    ep["head"] = "one"
    ep["camera"] = "jiwatto"
    ep["seriesLabel"] = a.label
    prot = ep.get("cast", {}).get("protagonist")

    # 字幕の色 → 話し手（人物が 1 人だけのカットから覚える）
    cap2char, last_expr = {}, {}
    for s in ep["slides"]:
        cs = [char_of(l["src"]) for l in s.get("layers", [])]
        cs = [c for c in cs if c]
        if len(cs) == 1 and s.get("cap"):
            cap2char.setdefault(s["cap"], cs[0][0])

    pan = 0
    added = 0
    for i, s in enumerate(ep["slides"]):
        if s.get("scene"):  # 場面の1枚絵（背景に人物まで描いてある）：人物を足さない・カメラの型だけ決める
            s.setdefault("shot", "hook" if i == 0 else ("anger" if s.get("camera") == "shake" else ["bust", "panR", "bust", "panL", "face"][i % 5]))
            continue
        layers = s.get("layers", [])
        chars = [l for l in layers if char_of(l["src"])]
        props = [l for l in layers if not char_of(l["src"])]
        for l in chars:
            c, e = char_of(l["src"])
            last_expr[c] = e
        if not chars and not s.get("noChar"):  # noChar: 物だけ見せるカット（話し手を足さない）
            others = ep.get("cast", {}).get("others") or []
            # ナレーション（navy）と私（pink）は主人公、相手（green など）は相手
            who = prot if s.get("cap") in ("navy", "pink", None) else (others[0] if others else cap2char.get(s.get("cap")) or prot)
            if who:
                fx = s.get("fx")
                e = {"gloom": "cry", "burstRed": "angry", "shuchu": "surprise"}.get(fx, "smile") if fx else last_expr.get(who, "smile")
                if e == "angry" and fx != "burstRed":
                    e = "smile"
                if not (STORY / f"{who}_{e}.png").exists():
                    e = next((x for x in EXPR if (STORY / f"{who}_{x}.png").exists()), None)
                if e:
                    chars = [{"src": f"{who}_{e}.png", "x": 0, "y": 0, "w": 0}]  # 位置は下で決める
                    added += 1
        # 物：左上に小さく（人物の後ろ）
        key = any(l["w"] >= 650 for l in props)  # 鍵になる物（大きく見せる）
        for l in props:
            iw, ih = size(l["src"])
            if l.get("keep"):
                l.update({"srcW": iw, "char": False, "outline": l.get("outline", True)})
                continue
            if key and l["w"] >= 650:
                w = int(min(ZMAX * iw, 900, l["w"]))
                l.update({"x": 540 if len(chars) == 0 else 470, "y": HEAD + 300})
            else:
                w = int(min(ZMAX * iw, 440, l["w"]))
                l.update({"x": 290, "y": HEAD + 320})
            l.update({"w": w, "srcW": iw, "char": False, "outline": l.get("outline", True)})
        if len(chars) == 1:
            if key:
                place_char(chars[0], 560, 800)
                # 鍵の物の文字を顔で隠さない：人物は物の下端より下から出す
                kp = max(props, key=lambda l: l["w"])
                kw_, kh_ = size(kp["src"])
                bottom = kp["y"] + kp["w"] * kh_ / kw_
                if not chars[0].get("keep"):
                    chars[0]["y"] = int(max(chars[0]["y"], bottom - 60))
            else:
                place_char(chars[0], 980 if not props else 860, 600 if props else 540)
        elif len(chars) >= 2 and all(l.get("keep") for l in chars[:2]):
            for l in chars[:2]:
                place_char(l, 0, 0)
            chars = chars[:2]
        elif len(chars) >= 2:
            place_char(chars[0], 720, 290)
            place_char(chars[1], 720, 800)
            chars = chars[:2]
        for l in chars:
            l.pop("anim", None)
            l["enter"] = "none"  # ハードカット：人物はカットの頭から出ている
        # 鍵の物は人物の後ろ、小物は人物の手前
        s["layers"] = ([l for l in props if key and l["w"] >= 500] + chars + [l for l in props if not (key and l["w"] >= 500)])
        # ショットの型
        if i == 0:
            s["shot"] = "hook"
        elif s.get("camera") == "shake":
            s["shot"] = "anger"
        elif len(chars) >= 2:
            s["shot"] = "panR" if pan % 2 == 0 else "panL"
            pan += 1
        elif s.get("fx") == "shuchu" or s.get("flash"):
            s["shot"] = "face"
        else:
            s["shot"] = "bust"
        s.pop("zoom", None)
        # 強調線（頭の左右）：つかみ・顔のアップ
        if s["shot"] in ("hook", "face") and chars:
            c0 = chars[-1]
            s.setdefault("marks", [])
            s["marks"] = [m for m in s["marks"] if m.get("type") != "accent"]
            s["marks"].append({"type": "accent", "x": c0["x"], "y": c0["y"] + 150, "size": int(c0["w"] * 0.55)})
        # marks は人物の位置が変わったので、人物の頭の横に置き直す
        if s.get("marks") and chars:
            top = chars[-1]
            for m in s["marks"]:
                if m["type"] == "accent":
                    continue
                m["x"] = min(980, top["x"] + top["w"] * 0.32)
                m["y"] = top["y"] + 90
    p.write_text(json.dumps(ep, ensure_ascii=False, indent=1) + "\n")
    print(f"{a.id}: {len(ep['slides'])} cuts, added speaker to {added} cuts")


if __name__ == "__main__":
    main()
