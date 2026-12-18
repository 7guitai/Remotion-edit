"""「敬語のエマちゃん」（emachan-chokotto-short）— 学校系スカット。参考：にちゃ子 Se0Vy7Wdtg0 の構成
（2 行の赤い帯「スカッと迷言集／〇〇ちゃん」、いじめ→「そして3月」→ 笑顔のまま一言で逆転）を、オリジナルの話で。
声は ずんだもん と 四国めたん の 2 人だけ（スタイル違いで役を分ける）。

  .venv/bin/python scripts/props/make_emachan_episode.py
"""
import json
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[2]
S = ROOT / "public" / "story"
GOTH = str(ROOT / "public" / "fonts" / "NotoSansJP-900.ttf")
FUDE = str(ROOT / "public" / "fonts" / "YujiSyuku-Regular.ttf")
F = lambda p, s: ImageFont.truetype(p, s)
ID = "emachan-chokotto-short"


def props():
    # 記録ノート（日付と出来事がびっしり）
    p = Image.new("RGBA", (900, 1120), (0, 0, 0, 0))
    d = ImageDraw.Draw(p)
    d.rounded_rectangle([20, 20, 880, 1100], 20, fill=(255, 253, 244, 255), outline=(60, 90, 160, 255), width=10)
    d.rectangle([20, 20, 880, 150], fill=(70, 110, 190, 255))
    d.text((450, 85), "きろく", font=F(GOTH, 70), fill="white", anchor="mm")
    rows = [("4/18", "上ばきをかくされた"), ("5/09", "教科書にらくがき"), ("6/02", "給食に消しゴム"), ("7/15", "体そう服をゴミ箱へ"),
            ("9/21", "「ウザい」と40回"), ("11/8", "机に「消えろ」"), ("1/27", "ノートを破られた")]
    for i, (dt, t) in enumerate(rows):
        y = 200 + i * 122
        d.line([60, y + 100, 840, y + 100], fill=(200, 205, 225, 255), width=3)
        d.text((70, y + 20), dt, font=F(GOTH, 52), fill=(216, 37, 28, 255))
        d.text((250, y + 22), t, font=F(FUDE, 56), fill=(40, 40, 50, 255))
    p.save(S / "ema_note.png")
    # ノートの束（クラス全員分）
    st = Image.new("RGBA", (1000, 760), (0, 0, 0, 0))
    cols = [(70, 110, 190), (216, 80, 110), (60, 160, 100), (230, 160, 40), (140, 90, 190), (60, 170, 190)]
    for i in range(12):
        x0 = 60 + (i % 6) * 22 + (i // 6) * 400
        y0 = 420 - (i % 6) * 64
        dd = ImageDraw.Draw(st)
        c = cols[i % 6]
        dd.rounded_rectangle([x0, y0, x0 + 440, y0 + 300], 14, fill=(255, 253, 244, 255), outline=c + (255,), width=8)
        dd.rectangle([x0, y0, x0 + 440, y0 + 70], fill=c + (255,))
        dd.text((x0 + 220, y0 + 36), "きろく", font=F(GOTH, 44), fill="white", anchor="mm")
    st.save(S / "ema_notes.png")
    # 落書きされた教科書
    t = Image.new("RGBA", (900, 680), (0, 0, 0, 0))
    d = ImageDraw.Draw(t)
    d.rounded_rectangle([10, 10, 890, 670], 16, fill=(250, 250, 245, 255), outline=(90, 90, 90, 255), width=8)
    d.line([450, 20, 450, 660], fill=(170, 170, 170, 255), width=6)
    d.text((230, 80), "国語 6", font=F(GOTH, 56), fill=(40, 40, 40, 255), anchor="mm")
    for y in range(160, 640, 60):
        d.line([50, y, 420, y], fill=(190, 190, 190, 255), width=4)
        d.line([480, y, 850, y], fill=(190, 190, 190, 255), width=4)
    d.text((670, 230), "ウザい", font=F(GOTH, 120), fill=(30, 30, 30, 255), anchor="mm")
    d.text((240, 420), "敬語やめろ", font=F(GOTH, 80), fill=(30, 30, 30, 255), anchor="mm")
    d.ellipse([560, 380, 800, 620], outline=(30, 30, 30, 255), width=10)
    d.arc([610, 470, 750, 580], 200, 340, fill=(30, 30, 30, 255), width=10)
    t.save(S / "ema_kyokasho.png")
    # 答辞（縦書き）
    r = Image.new("RGBA", (1000, 620), (0, 0, 0, 0))
    d = ImageDraw.Draw(r)
    d.rectangle([20, 20, 980, 600], fill=(255, 252, 240, 255), outline=(150, 120, 60, 255), width=10)
    def tate(x, y, t, size):
        for i, ch in enumerate(t):
            d.text((x, y + i * size * 1.05), ch, font=F(FUDE, size), fill=(30, 30, 30, 255), anchor="mt")
    tate(860, 70, "答辞", 150)
    tate(640, 80, "卒業生代表", 84)
    tate(500, 80, "エマ", 84)
    r.save(S / "ema_toji.png")


# ---------- 台本 ----------
# ずんだもん：私＝ノーマル 3、リナ＝ツンツン 7 ／ 四国めたん：エマ＝ノーマル 2、先生＝セクシー 4
WA, RINA, EMA, SEN = 3, 7, 2, 4


def B(src, x=540, w=900, **kw):
    """胸から上の絵。下の切れ目は画面の外へ"""
    sw, sh = Image.open(S / src).size
    d = {"src": src, "x": x, "y": 1920 - round(sh * w / sw) + 60, "w": w, "keep": True, "char": True}
    d.update(kw)
    return d


def P(src, x=540, y=900, w=700, **kw):
    d = {"src": src, "x": x, "y": y, "w": w, "keep": True, "char": False, "outline": True}
    d.update(kw)
    return d


ROOM, BACK, ROUKA, GYM = "bg_school_room.jpg", "bg_school_back.jpg", "bg_school_rouka.jpg", "bg_taiikukan.jpg"
CUTS = [
    # 0 フレーム目：リナの怒鳴り＋エマの笑顔（いきなり対立）
    dict(who=RINA, cap="red", text="その敬語\nほんとウザい！", speech="その敬語、ほんとウザい！", fx="burstRed", bg=ROOM,
         layers=[B("rn_angry.png", 300, 600, anim="rage"), B("em_smile.png", 790, 560, anim="bob")],
         marks=[{"type": "anger", "x": 420, "y": 1000, "size": 170}], se="don-1.mp3", shot="hook", intonation=1.5),
    dict(who=EMA, cap="pink", text="ご指摘ありがとう\nございます♪", speech="ごしてき、ありがとうございます", fx="sparkle",
         layers=[B("em_smile.png", 540, 940, anim="hop")], marks=[{"type": "sparkle", "x": 860, "y": 900, "size": 160}],
         se="kira2.mp3", shot="face", intonation=1.3),
    dict(who=WA, cap="navy", text="転校生のエマは\nいつも笑顔で敬語", speech="転校生のエマは、いつもえがおで敬語", bg=ROOM,
         layers=[B("em_laugh.png", 540, 860, anim="breathe")], shot="bust"),
    dict(who=WA, cap="navy", text="女王リナは\nそれが大嫌い", speech="女王リナは、それが大嫌い", fx="gloom",
         layers=[B("rn_angry.png", 540, 900, anim="wobble")], marks=[{"type": "gloomLines", "x": 540, "y": 1100, "size": 320}], shot="bust"),
    # いじめ 1：上履き
    dict(who=WA, cap="navy", text="ある朝 エマの\n上履きが消えた", speech="ある朝、エマの上ばきがきえた", bg=ROUKA,
         layers=[P("uwabaki.png", 540, 860, 640, anim="tremble")], marks=[{"type": "question", "x": 840, "y": 820, "size": 170}],
         se="surprise1.mp3", shot="bust"),
    dict(who=RINA, cap="red", text="あれ〜？\n上履きないの〜？", speech="あれー？上ばきないのー？", fx="spiral", bg=ROUKA,
         layers=[B("rn_laugh.png", 540, 920, anim="laugh")], se="stupid3.mp3", shot="face", intonation=1.5),
    dict(who=EMA, cap="pink", text="裸足の健康法\n始めてみますね♪", speech="はだしの健康法、はじめてみますね", fx="sparkle",
         layers=[B("em_idea.png", 540, 940, anim="hop")], marks=[{"type": "exclaim", "x": 850, "y": 900, "size": 150}],
         se="tsukkomi-1.mp3", shot="face", intonation=1.3),
    dict(who=RINA, cap="blue", text="は…？", fx="spiralBlue",
         layers=[B("rn_surprise.png", 540, 920, anim="tremble")], marks=[{"type": "sweat", "x": 800, "y": 950, "size": 130}],
         se="shock1.mp3", shot="face"),
    # いじめ 2：落書き
    dict(who=WA, cap="navy", text="次の日は\n教科書に落書き", speech="次の日は、教科書にらくがき", bg=ROOM,
         layers=[P("ema_kyokasho.png", 540, 860, 900, enter="drop")], se="papa1.mp3", shot="bust"),
    dict(who=EMA, cap="pink", text="この絵\nお上手なんですね♪", speech="この絵、おじょうずなんですね", fx="sparkle",
         layers=[B("em_laugh.png", 540, 940, anim="laugh")], marks=[{"type": "heart", "x": 840, "y": 900, "size": 130}],
         se="kira2.mp3", shot="face", intonation=1.3),
    dict(who=RINA, cap="red", text="なんで\n怒らないのよ！", speech="なんで怒らないのよ！", fx="burstRed",
         layers=[B("rn_angry.png", 540, 960, anim="rage")], marks=[{"type": "anger", "x": 800, "y": 900, "size": 180}],
         se="don-1.mp3", shot="anger", intonation=1.6),
    # 伏線：小さなノート
    dict(who=WA, cap="navy", text="エマは毎日\nノートに何か書く", speech="エマは毎日、ノートになにか書く", bg=BACK,
         layers=[B("em_think.png", 330, 640, anim="nod"), P("ema_note.png", 800, 960, 520, anim="float")],
         marks=[{"type": "question", "x": 790, "y": 980, "size": 130}], shot="panR"),
    dict(who=WA, cap="green", text="エマちゃん…\n平気なの？", speech="エマちゃん、へいきなの？", bg=BACK,
         layers=[B("wa_uchiki.png", 300, 520, anim="breathe"), B("em_smile.png", 790, 560, anim="bob")], shot="bust", intonation=0.9),
    dict(who=EMA, cap="pink", text="平気ですよ♪\n書くのは得意で", speech="へいきですよ。書くのはとくいで", bg=BACK,
         layers=[B("em_smile.png", 540, 920, anim="nod")], se="kira2.mp3", shot="face", intonation=1.2),
    # 山 1：そして3月
    dict(who=WA, cap="orange", text="そして3月", speech="そして、さんがつ", bg=GYM, flash=True,
         layers=[B("em_smile.png", 300, 560, anim="breathe"), B("rn_laugh.png", 790, 560, anim="laugh")], se="text-impact3.mp3", shot="hook"),
    dict(who=WA, cap="navy", text="答辞の代表が\n発表される日", speech="とうじの代表が、はっぴょうされる日", bg=GYM,
         layers=[P("ema_toji.png", 540, 860, 920, enter="drop")], se="papa1.mp3", shot="bust"),
    dict(who=RINA, cap="red", text="代表はどうせ\nアタシでしょ♪", speech="代表はどうせ、アタシでしょ", fx="burstYellow",
         layers=[B("rn_laugh.png", 540, 960, anim="laugh")], marks=[{"type": "sparkle", "x": 830, "y": 900, "size": 150}],
         se="chan-chan1.mp3", shot="face", intonation=1.4),
    dict(who=SEN, cap="orange", text="代表はリナさん\nではありません", speech="代表は、リナさんではありません", fx="shuchu", bg=ROOM,
         layers=[B("sensei_angry.png", 540, 760, anim="breathe")], se="shock2.mp3", shot="bust", intonation=1.1),
    dict(who=RINA, cap="blue", text="はぁ！？\nなんでよ！", speech="はぁ！？なんでよ！", fx="spiralBlue",
         layers=[B("rn_shock.png", 540, 960, anim="tremble")], marks=[{"type": "shock", "x": 540, "y": 860, "size": 220}],
         se="surprise1.mp3", shot="face", intonation=1.6),
    dict(who=SEN, cap="orange", text="一年分の記録が\n校長に届きました", speech="いちねんぶんの記録が、校長にとどきました", bg=ROOM,
         layers=[B("sensei_angry.png", 300, 640, anim="nod"), P("ema_note.png", 790, 1000, 500, anim="float")], se="papa1.mp3", shot="panR"),
    dict(who=WA, cap="navy", text="日付と出来事が\nびっしり", speech="ひづけと出来事が、びっしり", fx="shuchu",
         layers=[P("ema_note.png", 540, 760, 860, anim="stretch")], marks=[{"type": "exclaim", "x": 900, "y": 800, "size": 160}],
         se="text-impact3.mp3", shot="face"),
    dict(who=RINA, cap="red", text="あんたが\nチクったのね！？", speech="あんたがチクったのね！？", fx="burstRed",
         layers=[B("rn_angry.png", 300, 620, anim="lunge"), B("em_smile.png", 790, 560, anim="bob")],
         marks=[{"type": "anger", "x": 420, "y": 1000, "size": 170}], se="don-1.mp3", shot="anger", intonation=1.6),
    # 山 2：私の分
    dict(who=EMA, cap="pink", text="いいえ 私の分は\nまだ出してません", speech="いいえ。わたしのぶんは、まだ出してません", bg=ROOM,
         layers=[B("rn_shock.png", 300, 600, anim="tremble"), B("em_smile.png", 790, 600, anim="nod")], se="kira2.mp3", shot="face", intonation=1.1),
    dict(who=WA, cap="green", text="え…\n私の分！？", speech="え…わたしのぶん！？", fx="spiralBlue",
         layers=[B("wa_uchiki.png", 540, 640, anim="tremble")], marks=[{"type": "question", "x": 800, "y": 820, "size": 170}, {"type": "sweat", "x": 700, "y": 900, "size": 120}],
         se="surprise1.mp3", shot="bust", intonation=1.4),
    dict(who=WA, cap="orange", text="書いていたのは\nクラス全員", speech="書いていたのは、クラス全員", fx="burstYellow",
         layers=[P("ema_notes.png", 540, 820, 1000, enter="drop")], se="chan-chan1.mp3", shot="bust"),
    dict(who=WA, cap="navy", text="書き方を教えたのは\nエマだった", speech="書き方を教えたのは、エマだった", bg=BACK,
         layers=[B("wa_uchiki.png", 300, 520, anim="nod"), B("em_laugh.png", 790, 560, anim="hop")],
         marks=[{"type": "heart", "x": 540, "y": 1000, "size": 130}], shot="bust"),
    dict(who=RINA, cap="blue", text="う、うそでしょ…", fx="gloom",
         layers=[B("rn_cry.png", 540, 940, anim="tremble")], marks=[{"type": "gloomLines", "x": 540, "y": 1100, "size": 320}],
         se="shock1.mp3", shot="face", intonation=0.8),
    dict(who=EMA, cap="pink", text="怒るのは\n苦手なので", speech="怒るのは、にがてなので", bg=ROOM,
         layers=[B("rn_cry.png", 300, 600, anim="tremble"), B("em_smile.png", 790, 600, anim="breathe")], shot="face", intonation=1.1),
    dict(who=EMA, cap="red", text="記録で返すことに\nしたんです♪", speech="記録でかえすことに、したんです", fx="burstYellow",
         layers=[B("em_idea.png", 540, 960, anim="stretch")], marks=[{"type": "sparkle", "x": 860, "y": 880, "size": 170}],
         se="tsukkomi-1.mp3", shot="face", intonation=1.3),
    dict(who=WA, cap="navy", text="答辞を読んだのは\nエマだった", speech="とうじを読んだのは、エマだった", bg=GYM,
         layers=[B("em_laugh.png", 540, 820, anim="bob"), P("ema_toji.png", 540, 1300, 640)], se="kira2.mp3", shot="bust"),
    dict(who=WA, cap="green", text="エマちゃん…\n最強じゃん", speech="エマちゃん、さいきょうじゃん", bg=BACK,
         layers=[B("wa_uchiki.png", 300, 520, anim="hop"), B("em_laugh.png", 790, 560, anim="laugh")], shot="bust", intonation=1.2),
    dict(who=EMA, cap="pink", text="敬語って怒りを\n隠せるんですよ♪", speech="敬語って、怒りをかくせるんですよ", fx="sparkle",
         layers=[B("em_smile.png", 540, 960, anim="nod")], marks=[{"type": "sparkle", "x": 850, "y": 880, "size": 170}],
         se="kira2.mp3", shot="face", intonation=1.2),
]


def main():
    props()
    slides = []
    for c in CUTS:
        s = {"type": "story", "cap": c["cap"], "text": c["text"], "speech": c.get("speech", c["text"].replace("\n", "")),
             "seconds": 1.4, "speaker": c["who"], "layers": [], "shot": c.get("shot", "bust")}
        if s["shot"] == "anger":
            s["shot"] = "face"
        for l in c["layers"]:
            l = dict(l)
            l["enter"] = "none" if l.get("enter") in (None, "pop", "rise") else l["enter"]
            sw, sh = Image.open(S / l["src"]).size
            l["srcW"] = sw
            if l["src"] == "wa_uchiki.png":  # 全身の絵
                l["w"], l["y"] = 640, 860
            elif l.get("char") and l["w"] < 700:  # 2 ショットも顔が下に沈まないよう大きく
                l["w"] = 740
                l["x"] = 300 if l["x"] < 540 else 790
                l["y"] = 1920 - round(sh * 740 / sw) + 60
            s["layers"].append(l)
        if "bg" in c:
            s["bg"] = c["bg"]
            s["bgBlur"] = True
        if "fx" in c:
            s["fx"] = c["fx"]
        for k in ("marks", "intonation", "speed", "pitch", "flash"):
            if k in c:
                s[k] = c[k]
        s["speed"] = {WA: 1.3, RINA: 1.3, EMA: 1.2, SEN: 1.15}[c["who"]]
        if "se" in c:
            s["se"] = {"file": c["se"], "at": 0.0, "volume": 0.6}
        slides.append(s)
    import sys; sys.path.insert(0, str(Path(__file__).parent)); from cta import add_cta
    add_cta(slides, "em_laugh.png", WA)
    ep = {
        "id": ID, "style": "chokotto", "fps": 30, "head": "two", "camera": "jiwatto",
        "capStyle": "outline",
        "title": "いじめても笑顔で敬語の転校生「怒るのは苦手なので」→卒業式の答辞発表の日、クラスの女王が青ざめた理由",
        "storyTitle": ["スカッと迷言集", "敬語のエマちゃん"],
        "voice": {"speaker": WA, "speed": 1.3, "name": "ずんだもん"},
        "voiceNames": ["四国めたん"],
        "bgm": {"file": "oikakekko.mp3", "title": "追いかけっこキャッハー", "credit": "今川彰人オーケストラ", "opentracks": 6371,
                "page": "https://opentracks.com/bgm/detail/6371"},
        "bgmVolume": 0.16, "seCredit": "効果音ラボ", "illustrations": {"story": {"credit": "いらすとや"}},
        "cast": {"protagonist": "em", "type": "auto", "others": ["rn_angry"], "firstFrame": "two", "thumbAt": 0.5, "generated": []},
        "thumb": {"style": "vs", "quote": "怒るのは\n苦手なので♪", "other": "em_smile.png", "hero": "rn_angry.png",
                  "hook": "そして3月…", "label": "いじめても笑顔の転校生", "bg": "red"},
        "description": "上履きを隠されても、教科書に落書きされても、転校生のエマちゃんは笑顔で敬語のまま。毎日、小さなノートに何かを書いていた。\n\n※このお話はオリジナルのフィクションです。",
        "hashtags": ["ちょこっと日和", "スカッと", "スカッとする話", "学校", "いじめ", "創作", "Shorts"],
        "slides": slides,
    }
    (ROOT / "src" / "episodes" / f"{ID}.json").write_text(json.dumps(ep, ensure_ascii=False, indent=1), encoding="utf-8")
    print(len(slides), "cuts")


if __name__ == "__main__":
    main()
