"""金曜は君だけ帰れ v4：いらすとやのキャラを人物を消した背景（scenes/bg）に分けて置き、派手な動きをつける。
元の台本（v3 のいらすとや版）を土台にし、id は同じ（読み上げをそのまま使う）。
python3 scripts/props/make_kinyo_v4_episode.py <v3 の json> → src/episodes/kinyo-v3-chokotto-short.json"""
import json
import sys
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
STORY = ROOT / "public" / "story"
EID = "kinyo-v3-chokotto-short"
base = json.loads(Path(sys.argv[1]).read_text())
cur = json.loads((ROOT / "src" / "episodes" / f"{EID}.json").read_text())

# カット → 背景（ユーザーの場面画像から人物を消したもの）
PLAN = ["01", "01", "02", "03", "04", "05", "01", "06", "07", "08", "08", "09", "10", "11", "12", "12", "12", "12", "14", "14", "14",
        "15", "16", "17", "17", "17", "18", "18", "14", "19", "20", "20", "20", "20", "21", "21", "21", "21", "22", "22", "22", "23"]
POS1 = (540, 640)  # 1 人：x, 幅
POS2 = [(310, 560), (780, 580)]  # 2 人


def size(src):
    im = Image.open(STORY / src)
    return im.size


def place(src, x, cap, ytop):
    # 頭が ytop に来る大きさ（上限 cap）にして、下端を画面の下に合わせる
    iw, ih = size(src)
    r = ih / iw
    w = min(cap, (1940 - ytop) / r)
    return {"src": src, "x": x, "y": int(1940 - w * r), "w": int(w), "srcW": iw, "char": True}


def face(src):
    for k in ["angry", "cry", "smile", "laugh", "surprise", "think"]:
        if k in src:
            return k
    return "smile"


ANIM = {"angry": "rage", "cry": "sink", "smile": "bob", "laugh": "jump", "surprise": "stretch", "think": "nod"}
ENTER = ["pop", "slideL", "slideR", "rise", "pop", "drop"]
slides = []
for i, s in enumerate(base["slides"]):
    s = dict(s)
    chars = [l for l in s.get("layers", []) if l.get("char")]
    props = [l for l in s.get("layers", []) if not l.get("char")]
    shake = s.get("camera") == "shake"
    layers = []
    if len(chars) == 1:
        f = face(chars[0]["src"])
        l = place(chars[0]["src"], POS1[0] + (0 if not props else 190), 900 if not props else 680, 820 if not props else 1000)
        l["anim"] = "tremble" if (f == "cry" and shake) else ANIM[f]
        if shake and f == "angry":
            l["anim"] = "slam"
        l["enter"] = "none" if i == 0 else ENTER[i % len(ENTER)]
        layers.append(l)
    elif len(chars) == 2:
        for k, c in enumerate(chars):
            f = face(c["src"])
            l = place(c["src"], POS2[k][0], 760, 900 + 30 * k)
            l["anim"] = ANIM[f] if not shake else ("rage" if f == "angry" else "tremble")
            l["enter"] = "none" if i == 0 else ("pop" if k == 0 else "slideR")
            if k == 1 and i:
                l["at"] = 0.25
            layers.append(l)
    for p in props:
        q = dict(p)
        q["x"], q["y"], q["w"] = (290, 820, 420) if chars else (540, 820, 680)
        q.setdefault("enter", "drop")
        q["anim"] = "float"
        layers.append(q)
    s["layers"] = layers
    s["bg"] = f"scenes/bg/{PLAN[i]}.jpg"
    s.pop("bgColor", None)
    s.pop("bgBlur", None)
    s["shot"] = "anger" if shake else "bust"
    s["z"] = [1.0, 1.07] if i % 2 == 0 else [1.08, 1.0]
    s["focus"] = [0.5, 0.5]
    # 全画面の演出は山場だけ（怒り＝赤の放射、どん底＝青い渦、和解＝キラキラ）
    fx = s.get("fx")
    if fx == "gloom":
        fx = "spiralBlue" if i in (7, 25) else None
    if fx == "burstRed" and not shake:
        fx = "shuchu"
    if i == 22:
        fx = "spiral"
    if fx == "sparkle" and i not in (24, 41):
        fx = None
    if fx:
        s["fx"] = fx
    else:
        s.pop("fx", None)
    # 表情ごとの記号（人物の頭の横）
    marks = []
    if chars:
        f = face(chars[0]["src"])
        hx = layers[0]["x"]
        hy = layers[0]["y"]
        if f == "angry":
            marks.append({"type": "zigzag", "x": hx, "y": hy - 20, "size": 100})
            marks.append({"type": "anger", "x": hx + 230, "y": hy + 80, "size": 110})
        elif f == "cry" and i not in (24, 41):
            marks.append({"type": "wavy", "x": hx, "y": hy + 330, "size": 90})
        elif f == "surprise":
            marks.append({"type": "exclaim", "x": hx + 250, "y": hy + 40, "size": 140})
    if i == 17:  # 付箋は字幕の下・大きく
        layers[:] = [l for l in layers if l["src"] != "fusen_happyo.png"]
        layers.append({"src": "fusen_happyo.png", "x": 360, "y": 860, "w": 560, "srcW": 812, "char": False, "enter": "pop", "anim": "none", "rot": -5})
        marks = [{"type": "exclaim", "x": 700, "y": 900, "size": 150, "at": 0.3}]
    s["marks"] = marks
    s.pop("camera", None)
    if shake:
        s["camera"] = "shake"
    slides.append(s)

ep = {k: v for k, v in cur.items() if k != "slides"}
ep["thumb"] = {"char": "hi/pc_w_angry.png", "text": "子持ちだから\n外すんですか！", "cap": "pink", "bg": "red"}
ep["slides"] = slides
(ROOT / "src" / "episodes" / f"{EID}.json").write_text(json.dumps(ep, ensure_ascii=False, indent=1))
print("ok", len(slides))
