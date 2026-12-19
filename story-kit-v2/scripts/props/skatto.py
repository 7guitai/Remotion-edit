"""「スカッと迷言集」ショートの共通ビルダー（ずんだもん・四国めたんの声だけ／演出多め／最後にチャンネル登録）。
各話のスクリプト（make_<id>_episode.py）が CAST と CUTS を書いて build() を呼ぶ。

カットの書き方（dict）:
  who   : CAST のキー
  text  : 字幕（1 行 9 字以内・2 行まで。"\n" で改行）
  sp    : 読み（省略で text）
  m     : 演出のプリセット angry / smug / happy / shock / gloom / reveal / calm / cry
  L     : 人物・物 [B("x.png", "c"|"l"|"r"), P("x.png", y, w)]
  bg    : 背景（m の fx の代わりに背景の絵を出す）
  fx, se, marks, shot, flash, hold, inton : 個別に上書き
"""
import json
import sys
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
S = ROOT / "public" / "story"
sys.path.insert(0, str(Path(__file__).parent))
from cta import add_cta  # noqa: E402

ZUNDA = {"normal": 3, "tsun": 7, "ama": 1}
METAN = {"normal": 2, "tsun": 6, "sexy": 4, "ama": 0}

POS = {"c": (540, 1100), "l": (300, 740), "r": (790, 740)}
MARK_AT = {"c": (820, 980), "l": (440, 1080), "r": (930, 1080)}

PRESET = {
    "angry": dict(fx="burstRed", se="don-1.mp3", mark="anger", anim="rage", inton=1.5),
    "smug": dict(fx="burstYellow", se="chan-chan1.mp3", mark="sparkle", anim="laugh", inton=1.4),
    "happy": dict(fx="sparkle", se="kira2.mp3", mark="sparkle", anim="hop", inton=1.3),
    "shock": dict(fx="spiralBlue", se="surprise1.mp3", mark="sweat", anim="tremble", inton=1.5),
    "gloom": dict(fx="gloom", se="shock1.mp3", mark="gloomLines", anim="tremble", inton=0.8),
    "reveal": dict(fx="shuchu", se="text-impact3.mp3", mark="exclaim", anim="stretch", inton=1.2, flash=True),
    "cry": dict(fx="spiral", se="shock2.mp3", mark="sweat", anim="shake", inton=1.4),
    "calm": dict(se=None, mark=None, anim="breathe", inton=1.1),
}


def B(src, pos="c", **kw):
    """胸から上の人物。下の切れ目は画面の外。pos: c=1 人, l/r=2 ショット"""
    sw, sh = Image.open(S / src).size
    x, w = POS[pos]
    bust = kw.pop("bust", False)
    if sh / sw > 1.25 and not bust:  # 全身の絵
        w = min(w, 660)
        y = 1920 - round(sh * w / sw) - 60
    else:
        y = 1920 - round(sh * w / sw) + 60
    d = {"src": src, "x": x, "y": max(700, y), "w": w, "keep": True, "char": True, "srcW": sw, "enter": "none", "_pos": pos}
    d.update(kw)
    return d


def P(src, y=900, w=760, x=540, **kw):
    sw, _ = Image.open(S / src).size
    d = {"src": src, "x": x, "y": y, "w": w, "keep": True, "char": False, "outline": True, "srcW": sw, "enter": "none"}
    d.update(kw)
    return d


def check_lines(cuts):
    bad = [(i, l) for i, c in enumerate(cuts) for l in c["text"].split("\n") if len(l) > 9] + \
          [(i, c["text"]) for i, c in enumerate(cuts) if c["text"].count("\n") > 1]
    for i, l in bad:
        print("字幕が長い:", i, l)
    return not bad


def build(ID, band, title, desc, tags, cast, cuts, bgm, thumb, cta_hero, cta_who, speed=1.45, series="スカッと迷言集", head="two", blur=True, credit=None, cta=None):
    check_lines(cuts)
    slides = []
    for i, c in enumerate(cuts):
        who = cast[c["who"]]
        pr = PRESET.get(c.get("m", "calm"), PRESET["calm"])
        s = {"type": "story", "cap": who["cap"], "text": c["text"], "speech": c.get("sp", c["text"].replace("\n", "")),
             "seconds": 1.4, "speaker": who["spk"], "speed": who.get("speed", speed), "layers": [], "shot": c.get("shot", "bust")}
        layers = [dict(l) for l in c.get("L", [])]
        chars = [l for l in layers if l.get("char")]
        if chars and "anim" not in chars[0]:
            # 話し手（最初の人物）にプリセットの動き、ほかの人物は呼吸
            chars[0]["anim"] = pr["anim"]
        for l in layers:
            l.setdefault("anim", "breathe" if l.get("char") else "float")
        marks = c.get("marks")
        if marks is None and pr.get("mark") and chars:
            x, y = MARK_AT[chars[0].get("_pos", "c")]
            marks = [{"type": pr["mark"], "x": x, "y": y if pr["mark"] != "gloomLines" else y + 80, "size": 300 if pr["mark"] == "gloomLines" else 160}]
        for l in layers:
            l.pop("_pos", None)
        s["layers"] = layers
        if marks:
            s["marks"] = marks
        if "bg" in c:
            s["bg"], s["bgBlur"] = c["bg"], blur
            if "bgPos" in c:
                s["bgPos"] = c["bgPos"]
        elif c.get("fx", pr.get("fx")):
            s["fx"] = c.get("fx", pr.get("fx"))
        else:
            s["fx"] = "sparkle"
        if "fx" in c and "bg" in c:
            s["fx"] = c["fx"]
        se = c.get("se", pr.get("se"))
        if se:
            s["se"] = {"file": se, "at": 0.0, "volume": 0.6}
        s["intonation"] = c.get("inton", pr["inton"])
        if c.get("flash", pr.get("flash")):
            s["flash"] = True
        if "pitch" in who and "pitch" not in c:
            s["pitch"] = who["pitch"]
        for k in ("hold", "pitch"):
            if k in c:
                s[k] = c[k]
        if len(chars) == 1 and s["shot"] == "bust" and c.get("m") in ("angry", "shock", "cry", "smug") and "shot" not in c:
            s["shot"] = "face"
        slides.append(s)
    slides[0]["shot"] = "hook"
    add_cta(slides, cta_hero, cast[cta_who]["spk"], speed=cast[cta_who].get("speed", speed), **(cta or {}))
    ep = {
        "id": ID, "style": "chokotto", "fps": 30, "head": head, "camera": "jiwatto", "capStyle": "outline",
        "title": title, "storyTitle": [series, band],
        **({"bgCredit": credit} if credit else {}),
        "voice": {"speaker": 3, "speed": speed, "name": "ずんだもん"}, "voiceNames": ["四国めたん"],
        "bgm": bgm, "bgmVolume": 0.16, "seCredit": "効果音ラボ", "illustrations": {"story": {"credit": "いらすとや"}},
        "cast": {"protagonist": cta_hero.split("_")[0], "type": "auto", "others": [], "firstFrame": "two", "thumbAt": 0.5, "generated": []},
        "thumb": thumb,
        "description": desc + "\n\n※このお話はオリジナルのフィクションです。",
        "hashtags": tags,
        "slides": slides,
    }
    (ROOT / "src" / "episodes" / f"{ID}.json").write_text(json.dumps(ep, ensure_ascii=False, indent=1), encoding="utf-8")
    idx = ROOT / "src" / "episodes" / "index.ts"
    t = idx.read_text(encoding="utf-8")
    var = "".join(w.capitalize() if k else w for k, w in enumerate(ID.replace("-", " ").split()))
    if f'"./{ID}.json"' not in t:
        t = t.replace('import emachanChokottoShort from "./emachan-chokotto-short.json";',
                      f'import emachanChokottoShort from "./emachan-chokotto-short.json";\nimport {var} from "./{ID}.json";')
        t = t.replace("  emachanChokottoShort,\n", f"  emachanChokottoShort,\n  {var},\n")
        idx.write_text(t, encoding="utf-8")
    print(ID, len(slides), "cuts")
