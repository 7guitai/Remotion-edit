"""「派遣は会議室に入るな」（スカッと系）：いらすとやの表情キャラ＋人物を消した背景＋派手な動き。
python3 scripts/props/make_haken_episode.py → src/episodes/haken-kaigi-chokotto-short.json
背景 scenes/bg/NN.jpg（ユーザーの Gemini 画像から人物を消したもの・コミットしない）"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
EID = "haken-kaigi-chokotto-short"

# 話し手：私＝もち子さん(20)、課長＝玄野武宏(11)、社長＝麒ヶ島宗麟(53)
SPK = {"私": 20, "課": 11, "社": 53}
CAP = {"私": "red", "課": "blue", "社": "green"}
W = {"smile": "businesswoman1_smile", "angry": "businesswoman1_angry", "cry": "businesswoman1_cry", "laugh": "businesswoman1_laugh",
     "idea": "businesswoman2_idea", "shock": "businesswoman2_shock", "surprise": "businesswoman2_surprise", "think": "businesswoman2_think",
     "q": "businesswoman3_question", "tehe": "businesswoman3_tehe"}
K = {"smile": "suit_man_smile", "angry": "suit_man_angry", "cry": "suit_man_cry", "laugh": "suit_man_laugh", "niyari": "businessman8_niyari", "rage": "businessman7_angry"}
T = {"smile": "business_man1_1_smile", "angry": "business_man1_2_angry", "cry": "business_man1_3_cry", "laugh": "business_man1_4_laugh",
     "idea": "business_man2_1_idea", "shock": "business_man2_2_shock", "surprise": "business_man2_3_surprise", "think": "business_man2_4_think",
     "q": "business_man3_1_question", "tehe": "business_man3_4_tehe"}
B = {"smile": "kacho_smile", "surprise": "kacho_surprise", "cry": "kacho_cry", "angry": "kacho_angry", "think": "kacho_think", "laugh": "kacho_laugh"}
SRCW = {"business": 836, "kacho": 1272, "shacho": 804}

POS = {  # x, 上端 y, 幅（腰から上＋部屋が見える引き）
    "one": (540, 860, 640), "face": (540, 720, 900), "left": (290, 980, 560), "right": (800, 960, 580),
    "farL": (250, 1040, 500), "farR": (840, 1020, 520), "mid": (540, 940, 600),
}


def ch(who, face, pos="one", anim="breathe", enter="pop", flip=False, at=None):
    if who == "社":
        src = "hi/shacho_bust.png"
    else:
        src = f"hi/{({'私': W, '課': K}[who])[face]}.png"
    x, y, w = POS[pos]
    if who == "社":
        y += 40
    l = {"src": src, "x": x, "y": y, "w": w, "char": True, "enter": enter, "anim": anim,
         "srcW": 900}
    if flip:
        l["flip"] = True
    if at is not None:
        l["at"] = at
    return l


def mk(t, x, y, size=100, at=None, **kw):
    m = {"type": t, "x": x, "y": y, "size": size, **kw}
    if at is not None:
        m["at"] = at
    return m


S = []


def cut(who, text, speech, bg, layers, fx=None, marks=None, se=None, shake=False, z=(1.0, 1.06), focus=(0.5, 0.45), into=None, pitch=None, hold=None):
    s = {"type": "story", "cap": CAP[who], "text": text, "speech": speech, "seconds": 1.4, "speaker": SPK[who],
         "bg": f"scenes/bg/{bg}.jpg", "layers": layers, "z": list(z), "focus": list(focus), "shot": "bust"}
    if fx:
        s["fx"] = fx
    if marks:
        s["marks"] = marks
    if se:
        s["se"] = {"file": se[0], "at": 0, "volume": se[1] if len(se) > 1 else 0.6}
    if shake:
        s["camera"] = "shake"
        s["shot"] = "anger"
    if into:
        s["intonation"] = into
    if pitch:
        s["pitch"] = pitch
    if hold:
        s["hold"] = hold
    S.append(s)



def prop(src, x, y, w, rot=0, at=None, enter="pop", anim="float"):
    l = {"src": src, "x": x, "y": y, "w": w, "char": False, "enter": enter, "anim": anim, "rot": rot, "outline": True}
    if at is not None:
        l["at"] = at
    return l


TEIAN = "teian_yamada.png"
PAGE = "teian_page.png"
# ---- 1. 冒頭・日常 ----
cut("課", "作成者は俺にしろ\n派遣は会議室来るな", "さくせいしゃは、おれにしろ。はけんは、会議室に来るな", "05",
    [ch("私", "shock", "left", "tremble", "none"), ch("課", "angry", "right", "rage", "none")],
    marks=[mk("zigzag", 790, 820, 110), mk("wavy", 300, 1250, 80)], se=("text-impact3.mp3", 0.7), into=1.3, pitch=-0.02)
cut("私", "10分後、赤い丸で\n課長は終わる", "じゅっぷんご、あかいまるで、課長はおわる", "05",
    [ch("課", "niyari", "one", "laugh", "pop")], fx="spiralBlue", marks=[mk("word", 830, 860, 120, text="…!?", rot=10)], se=("gogogogo1.mp3", 0.5))
cut("私", "38歳 派遣の私\nまた契約外の資料", "さんじゅうはっさい、はけんのわたし。また、けいやくがいの資料だ", "01",
    [ch("私", "smile", "one", "nod", "slideL")], z=(1.15, 1.0))
cut("課", "残業はつかないぞ\n嫌なら更新なしだ", "ざんぎょうは、つかないぞ。いやなら、こうしんなしだ", "01",
    [ch("課", "niyari", "right", "wobble", "slideR"), prop(TEIAN, 300, 900, 520, rot=-8, at=0.2)], marks=[mk("word", 830, 860, 100, text="ニヤッ", rot=12)], se=("papa1.mp3", 0.5))
cut("課", "派遣は\nお茶くみだけしてろ", "はけんは、おちゃくみだけしてろ", "01",
    [ch("課", "laugh", "face", "laugh", "pop")], fx="shuchu", marks=[mk("zigzag", 540, 680, 120)], se=("tsukkomi-1.mp3", 0.7), into=1.4, shake=True)
cut("私", "母の介護で退職し\n戻れたのは派遣だけ", "母のかいごでたいしょくし、もどれたのは、はけんだけ", "04",
    [ch("私", "cry", "one", "sink", "fade")], fx="gloom", z=(1.0, 1.1), focus=(0.4, 0.6))
cut("課", "今から大口客の\n大河内社長が来る", "いまから、おおぐちきゃくの、おおこうち社長が来る", "21",
    [ch("課", "smile", "one", "hop", "pop")], se=("surprise1.mp3", 0.5), z=(1.1, 1.0))
cut("私", "その名に手が止まり\n赤丸をそっと書いた", "その名前に、手がとまり。あかまるを、そっと書いた", "14",
    [ch("私", "idea", "left", "nod", "rise"), prop(PAGE, 790, 1000, 420, rot=5, at=0.3)], se=("kira2.mp3", 0.5), z=(1.0, 1.1))
cut("課", "この提案書で\n契約は確実だ", "この提案書で、けいやくはかくじつだ", "21",
    [ch("課", "laugh", "right", "wobble", "none"), prop(TEIAN, 300, 880, 560, rot=6, enter="drop")], fx="burstYellow", se=("don-1.mp3", 0.5))
cut("課", "お茶を出したら\nすぐ消えろ", "おちゃを出したら、すぐきえろ", "07",
    [ch("課", "angry", "one", "lunge", "pop")], marks=[mk("anger", 860, 800, 130)], se=("text-impact3.mp3", 0.6), into=1.3)

# ---- 2. 商談 ----
cut("私", "10分後\n商談が始まった", "じゅっぷんご、しょうだんが始まった", "20",
    [ch("課", "smile", "mid", "wobble", "slideR")], z=(1.25, 1.05), focus=(0.5, 0.5))
cut("課", "自信作の提案書\nご覧ください！", "じしんさくの提案書です、ごらんください！", "20",
    [ch("社", "", "right", "breathe", "none"), ch("課", "laugh", "farL", "jump", "pop"), prop(TEIAN, 560, 1180, 420, rot=-4, at=0.3)], se=("chan-chan1.mp3", 0.5), into=1.3)
cut("社", "ほう…\n君が作ったのか", "ほう。きみが作ったのか", "20",
    [ch("社", "", "one", "nod", "none")], z=(1.0, 1.12), focus=(0.5, 0.4))
cut("課", "もちろんです\n徹夜しました！", "もちろんです！てつやしました！", "20",
    [ch("課", "niyari", "one", "wobble", "pop")], fx="burstYellow", marks=[mk("word", 830, 840, 120, text="ドヤ", rot=12)], se=("papa1.mp3", 0.5), into=1.3)
cut("社", "末尾の赤い二重丸\n何の印か説明を", "まつびの、あかいにじゅうまる。なんのしるしか、せつめいを", "20",
    [prop(PAGE, 360, 760, 560, rot=-3, enter="rise", anim="none"), ch("社", "", "farR", "breathe", "none")], marks=[mk("question", 860, 900, 140, at=0.3)], se=("shock1.mp3", 0.5))
cut("課", "私の必勝マークです\n縁起担ぎで毎回必ず", "わたしの、ひっしょうマークです！えんぎかつぎで、まいかい、かならず", "20",
    [ch("課", "niyari", "one", "wobble", "pop")], fx="burstYellow", marks=[mk("word", 830, 840, 120, text="ドヤ", rot=12)], se=("papa1.mp3", 0.5), into=1.3)
cut("私", "そのとき私が\nお茶を運んだ", "そのとき、わたしが、おちゃを運んだ", "20",
    [ch("私", "smile", "one", "bob", "slideL")], z=(1.0, 1.08))
cut("社", "…佐藤さん！？", "さとうさん！？", "20",
    [ch("社", "", "one", "stretch", "pop")], fx="burstYellow", marks=[mk("exclaim", 880, 820, 170), mk("spike", 180, 860, 110)], se=("surprise1.mp3", 0.7), into=1.4)
cut("課", "えっ？\nなぜ派遣の名を…", "えっ？なぜ、はけんの名前を", "20",
    [ch("課", "cry", "one", "tremble", "none")], marks=[mk("sweat", 880, 820, 120), mk("wavy", 540, 1200, 120)], se=("shock2.mp3", 0.5))
cut("私", "社長は私に\n深く頭を下げた", "社長は、わたしに、ふかく頭を下げた", "20",
    [ch("社", "", "right", "bow", "none"), ch("私", "surprise", "farL", "tremble", "pop", at=0.3)], z=(1.0, 1.08))
cut("社", "この人は\n私の大恩人だ", "この人は、わたしの、だいおんじんだ", "20",
    [ch("社", "", "one", "nod", "none")], fx="sparkle", se=("kira2.mp3", 0.5), z=(1.08, 1.0))
cut("社", "12年前\n潰れかけた店を", "じゅうにねんまえ、つぶれかけた、うちの店を", "21",
    [ch("社", "", "right", "breathe", "fade"), ch("私", "smile", "farL", "hop", "fade")], z=(1.0, 1.1))
cut("社", "立て直した提案書に\n責任の二重丸を！", "たてなおした、ていあんしょに、せきにんの、にじゅうまるを！", "21",
    [ch("私", "laugh", "one", "hop", "pop")], z=(1.1, 1.0))
cut("社", "縁起担ぎだと？\n佐藤さんの流儀だ！", "えんぎかつぎだと？さとうさんの、りゅうぎだ！", "20",
    [prop(PAGE, 540, 720, 680, rot=2, enter="pop", anim="none")], marks=[mk("exclaim", 900, 760, 150, at=0.3)], se=("correct2.mp3", 0.6), z=(1.0, 1.12), focus=(0.5, 0.75))
cut("私", "作成者は課長です\n私はすぐ消えますね", "さくせいしゃは、課長です。わたしは、すぐ、きえますね", "20",
    [ch("私", "smile", "one", "nod", "pop")], fx="shuchu", se=("text-impact3.mp3", 0.6), into=0.9)
cut("課", "い、いや彼女には\n少し手伝わせただけ", "い、いや、かのじょには、すこし手伝わせただけで", "20",
    [ch("課", "cry", "one", "tremble", "none")], fx="spiralBlue", marks=[mk("sweat", 880, 820, 120), mk("wavy", 540, 1200, 120)], into=1.3)
cut("社", "すぐ消えろと…\n言われたのかね？", "すぐきえろと、いわれたのかね？", "20",
    [ch("社", "", "one", "breathe", "none")], fx="gloom", se=("shock2.mp3", 0.6), z=(1.0, 1.2), focus=(0.5, 0.35), hold=0.4)
cut("社", "徹夜した、だと？\n恩人の手柄を盗むな", "てつやした、だと？おんじんのてがらを、ぬすむな！", "20",
    [ch("社", "", "face", "rage", "none")], fx="spiral", marks=[mk("anger", 880, 760, 150), mk("zigzag", 540, 640, 140)],
    se=("text-impact3.mp3", 0.9), shake=True, into=1.6, pitch=0.03)
cut("社", "契約は白紙だ\n虚偽も役員へ伝える", "けいやくは、はくしだ。きょぎも、やくいんへつたえる", "20",
    [ch("社", "", "one", "slam", "none")], fx="burstRed", marks=[mk("zigzag", 540, 700, 120)], se=("don-1.mp3", 0.8), shake=True, into=1.5)
cut("課", "そ、それだけは…！\n俺の昇進が消える！", "そ、それだけは！おれの、しょうしんがきえる！", "20",
    [ch("課", "cry", "one", "bow", "none")], marks=[mk("sweat", 880, 820, 120)], se=("shock1.mp3", 0.6), into=1.4)

# ---- 3. 真相・救い ----
cut("社", "佐藤さん\nなぜ派遣に？", "さとうさん、なぜはけんに？", "16",
    [ch("社", "", "right", "nod", "pop"), ch("私", "think", "farL", "breathe", "pop", at=0.2)], z=(1.0, 1.08))
cut("私", "30代後半の復帰は\n書類すら通らず…", "さんじゅうだいこうはんの、ふっきは、しょるいすら、とおらず", "16",
    [ch("私", "cry", "one", "sink", "none")], fx="gloom")
cut("社", "契約満了のあと\nうちへ来てほしい", "けいやくまんりょうのあと、うちへ来てほしい", "16",
    [ch("社", "", "right", "nod", "none"), ch("私", "surprise", "farL", "stretch", "pop", at=0.3)], fx="sparkle", se=("kira2.mp3", 0.6))
cut("私", "…ぜひ\nお願いします！", "ぜひ、おねがいします！", "16",
    [ch("私", "laugh", "one", "hop", "pop")], marks=[mk("sparkle", 860, 820, 110)], se=("heart2.mp3", 0.5), into=1.3)

# ---- 4. スカッと・回収 ----
cut("私", "契約が終わり\n社長の会社へ", "けいやくがおわり、社長の会社へ", "16",
    [ch("私", "laugh", "one", "jump", "pop")], fx="burstYellow", se=("chan-chan1.mp3", 0.6))
cut("私", "降格し雑用係の課長\n何度も電話が来る", "こうかくして、ざつようがかりの課長から、なんども、でんわがくる", "12",
    [ch("課", "cry", "one", "sink", "drop")], se=("don-1.mp3", 0.6), z=(1.15, 1.0))
cut("課", "なぜ俺がお茶くみを\n佐藤、戻ってくれ！", "なぜおれが、おちゃくみを！さとう、もどってくれ！", "12",
    [ch("課", "cry", "face", "tremble", "none")], fx="spiralBlue", marks=[mk("wavy", 540, 1150, 130)], into=1.3)
cut("社", "佐藤さん\n会議室へどうぞ", "さとうさん、会議室へどうぞ", "05",
    [ch("社", "", "right", "nod", "pop"), ch("私", "smile", "farL", "bob", "slideL", at=0.2)], z=(1.0, 1.08))
cut("私", "はい、失礼します！\n今度は私の名前で！", "はい、しつれいします！こんどは、わたしの名前で！", "05",
    [ch("私", "laugh", "one", "jump", "slam")], fx="burstYellow", marks=[mk("sparkle", 860, 820, 110)], se=("correct2.mp3", 0.6), into=1.3)

ep = {
    "id": EID, "style": "chokotto", "fps": 60, "head": "one", "seriesLabel": "スカッとする話", "camera": "jiwatto", "capStyle": "outline",
    "title": "「派遣は会議室に入るな」と言う課長→大口の商談の日、取引先の社長が真っ先に頭を下げたのは…",
    "storyTitle": ["ちょこっと日和", "派遣は会議室に入るな"],
    "voice": {"speaker": 20, "speed": 1.3, "name": "もち子さん"}, "voiceNames": ["玄野武宏", "麒ヶ島宗麟"],
    "bgm": {"file": "kimyou_annainin.mp3", "title": "奇妙な案内人", "credit": "MATSU", "page": "https://opentracks.com/bgm/detail/12153", "opentracks": 12153},
    "bgmVolume": 0.16, "seCredit": "効果音ラボ", "illustrations": {"story": {"credit": "いらすとや"}},
    "cast": {"protagonist": "businesswoman", "type": "haken-30s", "others": ["suit_man", "shacho"], "firstFrame": "two", "thumbAt": 20.0},
    "thumb": {"char": "hi/suit_man_angry.png", "text": "派遣は\n会議室に入るな", "cap": "blue", "bg": "red"},
    "description": "母の介護で営業を辞め、38歳で派遣社員に。「派遣は会議室に入るな」と言い放つ課長。大口の商談の日、お茶を運んだ私を見た取引先の社長は――。\n\n※このお話はオリジナルのフィクションです。",
    "hashtags": ["ちょこっと日和", "スカッとする話", "スカッと", "職場", "派遣", "Shorts"],
    "slides": S,
}
out = ROOT / "src" / "episodes" / f"{EID}.json"
out.write_text(json.dumps(ep, ensure_ascii=False, indent=1))
print("ok", len(S))
