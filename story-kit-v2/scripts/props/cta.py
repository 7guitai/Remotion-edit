"""ショートの最後に付ける「チャンネル登録」のカット（ユーザー指定 2026-12-19）。

  from cta import add_cta
  add_cta(slides, hero_png, speaker=3)
"""
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[2]
S = ROOT / "public" / "story"
GOTH = str(ROOT / "public" / "fonts" / "NotoSansJP-900.ttf")


def button():
    p = S / "cta_button.png"
    im = Image.new("RGBA", (900, 300), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([14, 24, 886, 290], 70, fill=(120, 0, 0, 255))  # 影
    d.rounded_rectangle([10, 10, 880, 270], 70, fill=(230, 20, 30, 255), outline=(255, 255, 255, 255), width=10)
    # ベル
    cx, cy = 125, 140
    d.pieslice([cx - 60, cy - 70, cx + 60, cy + 50], 180, 360, fill="white")
    d.rectangle([cx - 60, cy - 10, cx + 60, cy + 40], fill="white")
    d.polygon([(cx - 80, cy + 45), (cx + 80, cy + 45), (cx + 60, cy + 20), (cx - 60, cy + 20)], fill="white")
    d.ellipse([cx - 18, cy + 45, cx + 18, cy + 80], fill="white")
    d.text((545, 140), "チャンネル登録", font=ImageFont.truetype(GOTH, 88), fill="white", anchor="mm")
    im.save(p)
    return p.name


def add_cta(slides, hero, speaker, speed=1.3, text="スカッとしたら\nチャンネル登録♪", speech="スカッとしたら、チャンネル登録してね！"):
    b = button()
    hw, hh = Image.open(S / hero).size
    w = 700
    slides[-1]["hold"] = 0.5  # 最後のセリフが切れて聞こえないように
    slides.append({
        "type": "story", "cap": "red", "text": text, "speech": speech, "seconds": 1.4, "speaker": speaker, "speed": speed,
        "shot": "bust", "fx": "sparkle", "hold": 0.6, "intonation": 1.3,
        "layers": [
            {"src": hero, "x": 540, "y": 720, "w": w, "keep": True, "char": True, "anim": "hop", "enter": "none", "srcW": hw},
            {"src": b, "x": 540, "y": 1360, "w": 860, "keep": True, "char": False, "outline": False, "anim": "breathe", "enter": "drop", "srcW": 900},
        ],
        "marks": [{"type": "heart", "x": 860, "y": 900, "size": 140}],
        "se": {"file": "kira2.mp3", "at": 0.0, "volume": 0.6},
    })
