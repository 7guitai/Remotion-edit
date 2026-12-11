#!/usr/bin/env python3
"""台本 episodes/<id>.json → 音声(VOICEVOX) → タイムライン → (任意)レンダリング＋BGM＋音量調整

使い方:
  python3 scripts/build.py ep01            # 音声とタイムラインだけ作る（Studioで確認できる）
  python3 scripts/build.py ep01 --render   # out/<id>.mp4 まで作る（-14 LUFS）
  python3 scripts/build.py ep01 --render --frames 0-300   # 一部だけ書き出して確認
"""
import argparse
import hashlib
import json
import math
import os
import re
import struct
import subprocess
import sys
import urllib.parse
import urllib.request
import wave
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PUB = ROOT / "public"
CHAR = "konoha"
FPS = 30
LEAD = 7  # 効果音から声までの間（フレーム）
VV = os.environ.get("VOICEVOX_URL", "http://127.0.0.1:50021")
CHROME = os.environ.get(
    "REMOTION_CHROME",
    "/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell",
)

# VOICEVOX が苦手な語の読み（say を書かなかったときに使う）
READ = [
    ("Claude Code", "クロードコード"), ("Claude", "クロード"), ("Gemini", "ジェミニ"), ("Neon", "ネオン"),
    ("ChatGPT", "チャットジーピーティー"), ("YouTube", "ユーチューブ"), ("Remotion", "リモーション"),
    ("VOICEVOX", "ボイスボックス"), ("ffmpeg", "エフエフエムペグ"), ("JSON", "ジェイソン"), ("BGM", "ビージーエム"),
    ("API", "エーピーアイ"), ("AI", "エーアイ"), ("PC", "パソコン"), ("CPU", "シーピーユー"), ("GPU", "ジーピーユー"),
    ("LUFS", "ラフス"), ("Shorts", "ショーツ"), ("CTR", "シーティーアール"), ("SE", "エスイー"), ("OK", "オーケー"),
    ("Mac", "マック"), ("Windows", "ウィンドウズ"), ("Python", "パイソン"), ("Blender", "ブレンダー"),
    ("1本", "いっぽん"), ("1回", "いっかい"), ("4つ", "よっつ"), ("4本", "よんほん"), ("%", "パーセント"),
    ("〜", "から"), ("→", "、"), ("×", "かける"), ("&", "アンド"), ("vs", "バーサス"), ("VS", "バーサス"),
]

POSE_ALIAS = {"explain": "idle", "talk": "idle", "happy": "cheer", "sad": "trouble", "shock": "surprise"}
# 立ち絵が無いポーズは近いポーズ＋感情マーク（？・汗・キラキラ等）で表す
FALLBACK = {"think": "idle", "trouble": ["sad", "surprise"], "wave": "cheer", "smug": "idle", "finger": "point", "laptop": "point", "idle": "idle"}
_AVAIL = {}


def resolve_pose(character: str, pose: str):
    """(使う立ち絵, 感情マーク) を返す"""
    if character not in _AVAIL:
        d = PUB / "chars" / character
        _AVAIL[character] = {p.stem for p in d.glob("*.png") if not p.stem.endswith("_talk")} if d.exists() else set()
    avail = _AVAIL[character]
    p = POSE_ALIAS.get(pose, pose)
    if p in avail:
        return p, None
    fb = FALLBACK.get(p, "idle")
    for c in (fb if isinstance(fb, list) else [fb]):  # 候補を順に（しょんぼり顔が無いキャラは驚き顔）
        if c in avail:
            return c, p
    return "idle", p

SFX_ROLE = {
    "cards": "nyu1", "flow": "nyu1", "steps": "slide1", "vs": "text-impact2", "terminal": "typewriter-1",
    "chat": "message-display1", "bars": "data-display1", "big": "jajean1", "quote": "pa1", "title": "pa1",
    "check": "decision22", "meter": "data-display1", "scatter": "data-analysis1", "image": "kira1",
    # 「ポコッ」の繰り返しを避ける: 実画面・写真・切りかえはそれぞれ別の音
    "screen": "description-window1", "gallery": "papa1", "phones": "papa1", "flip": "kira1",
}


def say_of(text: str) -> str:
    s = re.sub(r"[{}]", "", text).replace("\n", "")
    for a, b in READ:
        s = s.replace(a, b)
    return s


def http(path, data=None, params=None):
    url = VV + path + ("?" + urllib.parse.urlencode(params) if params else "")
    req = urllib.request.Request(url, data=data, method="POST", headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=120) as r:
        return r.read()


def synth(text: str, voice: dict, out: Path):
    if out.exists():
        return
    q = json.loads(http("/audio_query", b"", {"text": text, "speaker": voice["speaker"]}))
    if voice.get("kana"):
        # アクセントを手で直す（AquesTalk 風の記法: ' がアクセント、/ が区切り、、が息つぎ）
        q["accent_phrases"] = json.loads(http("/accent_phrases", b"", {"text": voice["kana"], "speaker": voice["speaker"], "is_kana": "true"}))
    q["speedScale"] = voice.get("speed", 1.15)
    q["pitchScale"] = voice.get("pitch", 0.0)
    q["intonationScale"] = voice.get("intonation", 1.15)
    q["volumeScale"] = voice.get("volume", 1.0)
    if voice.get("floor"):
        # 速く読むと短い音がつぶれる（ジェミニ→ジュミニ、おしえてね→おしえね）。子音と母音に最低の長さをつける
        cmin, vmin = voice["floor"]
        for ap in q["accent_phrases"]:
            for m in ap["moras"]:
                if m.get("consonant") and (m.get("consonant_length") or 0) < cmin:
                    m["consonant_length"] = cmin
                vm = vmin * 1.35 if len(m["text"]) > 1 else vmin  # ジェ・シュなどの小さい字の音は長めに
                if m["vowel"] not in ("N", "cl", "pau") and m["vowel_length"] < vm:
                    m["vowel_length"] = vm
    q["prePhonemeLength"] = 0.04
    q["postPhonemeLength"] = 0.06
    wav = http("/synthesis", json.dumps(q).encode(), {"speaker": voice["speaker"]})
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_bytes(wav)


def wav_info(p: Path):
    with wave.open(str(p)) as w:
        n, sr, ch, sw = w.getnframes(), w.getframerate(), w.getnchannels(), w.getsampwidth()
        raw = w.readframes(n)
    samples = struct.unpack("<%dh" % (len(raw) // 2), raw)[::ch]
    dur = n / sr
    hop = sr // FPS
    rms = []
    for i in range(0, len(samples), hop):
        seg = samples[i : i + hop]
        rms.append(math.sqrt(sum(x * x for x in seg) / max(1, len(seg))) if seg else 0.0)
    return dur, rms


def mouth_of(rms):
    if not rms:
        return ""
    peak = max(rms) or 1
    on = [r > peak * 0.13 for r in rms]
    out = []
    run = 0
    for v in on:
        if v:
            out.append("1" if (run // 2) % 2 == 0 else "0")  # 2フレーム開・2フレーム閉
            run += 1
        else:
            out.append("0")
            run = 0
    return "".join(out)


_LOUD = {}


def sfx_vol(name: str, rel: float = 1.0) -> float:
    """効果音ごとの音量差をならす（声より6〜8dB下が目安）"""
    p = PUB / "sfx" / f"{name}.mp3"
    if name not in _LOUD:
        r = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(p), "-af", "volumedetect", "-f", "null", "-"], capture_output=True, text=True)
        m = re.search(r"max_volume: (-?[\d.]+) dB", r.stderr)
        _LOUD[name] = float(m.group(1)) if m else -3.0
    target_peak = -11.0  # 声のピーク(-1〜-3dB)より 8〜10dB 下
    return round(min(1.0, 10 ** ((target_peak - _LOUD[name]) / 20) * rel), 3)


_ANCH = {}
LOG = []
CUTS = []  # BGM を止める区間（秒）
ALTS = []  # 別のBGMに切りかえる区間 [開始秒, 終了秒, ファイル, 音量]


def anchor(vis, kind, val):
    """"@名前" を、スクショ作成時に記録した位置（public/shots/anchors.json）に置きかえる"""
    if not (isinstance(val, str) and val.startswith("@")):
        return val
    if not _ANCH:
        ap = PUB / "shots" / "anchors.json"
        _ANCH.update(json.loads(ap.read_text(encoding="utf-8")) if ap.exists() else {})
    r = _ANCH.get(vis.get("src", ""), {}).get(val[1:])
    if not r:
        print(f"  ! anchor {val} not found in {vis.get('src')}")
        return None
    x, y, w, h = r
    if kind == "box":
        return [round(v, 4) for v in r]
    sc = max(1.0, min(2.2, 0.78 / max(w, 0.01), 0.62 / max(h, 0.01)))
    return [round(x + w / 2, 4), round(y + h / 2, 4), round(sc, 3)]


def merge_cuts(cuts, gap=0.7):
    """近い無音区間はひとつにまとめる（BGMが一瞬だけ戻るのを防ぐ）"""
    out = []
    for a, b in sorted(cuts):
        if out and a - out[-1][1] < gap:
            out[-1][1] = max(out[-1][1], b)
        else:
            out.append([a, b])
    return [[round(a, 2), round(b, 2)] for a, b in out]


def write_meta():
    """立ち絵ごとのまばたき差分の有無を src/charsMeta.json に書く（Remotion 側が読む）"""
    meta = {}
    for d in sorted((PUB / "chars").glob("*")):
        if d.is_dir():
            meta[d.name] = {"blink": sorted(p.stem[:-6] for p in d.glob("*_blink.png") if not p.stem.endswith("_talk_blink"))}
    (ROOT / "src" / "charsMeta.json").write_text(json.dumps(meta, ensure_ascii=False), encoding="utf-8")


def build(ep_id: str):
    write_meta()
    ep = json.loads((ROOT / "episodes" / f"{ep_id}.json").read_text(encoding="utf-8"))
    AUTO_GAP = int(ep.get("sfxGap", 180))  # 自動の効果音どうしの最小間隔（フレーム）
    global CHAR
    CHAR = ep.get("character", "konoha")
    voice = ep.get("voice", {"speaker": 8, "speed": 1.18})
    vdir = PUB / "voice" / ep_id
    audio, sfx, scenes = [], [], []
    t = 0

    last_auto = [-999]

    POSE_SFX = {"surprise": "surprise1", "trouble": "shrink1", "think": "question1", "finger": "pa1", "smug": "kira1", "cheer": "kira2"} if ep.get("poseSfx") else {}
    last_mood = [None]
    in_body = [False]  # 本編（side/outro）だけで鳴らす。イントロ・見出しは専用の音がある

    def auto_sfx(name, at, rel=1.0, length=None, gap=AUTO_GAP):
        """図の切りかえ・赤枠などで自動で鳴らす音。前の自動音から gap フレーム以内なら鳴らさない（鳴らしすぎ防止）"""
        if at - last_auto[0] < gap:
            return
        last_auto[0] = at
        add_sfx(name, at, rel, length)

    def add_sfx(name, at, rel=1.0, length=None):
        """length: フレーム数。指定すると最後の10フレームでフェードして切る（余韻が声にかぶらないように）"""
        if name and (PUB / "sfx" / f"{name}.mp3").exists():
            e = {"src": f"sfx/{name}.mp3", "at": int(at), "volume": sfx_vol(name, rel)}
            if length:
                e["len"] = int(length)
            sfx.append(e)

    def make_line(spec, at, default_pose="idle"):
        text = spec.get("text", "")
        if spec.get("silent"):
            # 声なしの行（実際の動画クリップを流す間など）。silent = フレーム数
            s, frames, rms = "", int(spec["silent"]), []
        else:
            s = spec.get("say") or say_of(text)
            v = {**voice, **{k: spec[k] for k in ("speed", "pitch", "intonation", "kana") if k in spec}}
            key = hashlib.md5(json.dumps([s, v], ensure_ascii=False).encode()).hexdigest()[:12]
            wp = vdir / f"{key}.wav"
            synth(s, v, wp)
            dur, rms = wav_info(wp)
            frames = math.ceil(dur * FPS)
            audio.append({"src": f"voice/{ep_id}/{key}.wav", "at": int(at), "volume": 1.0})
        gap = spec.get("gap", 9 if re.search(r"[。？！?!]$", s) else 5) + spec.get("hold", 0)  # hold: 図を読む時間
        if spec.get("bgmCut"):
            CUTS.append((max(0, at - spec.get("_lead", 0) - 4) / FPS, (at + frames + 8) / FPS))
        if "bgmAlt" in spec:
            # 別のBGMに切りかえる（false でもとの曲にもどす）
            if ALTS and ALTS[-1][1] is None:
                ALTS[-1][1] = (at - spec.get("_lead", 0)) / FPS
            if spec["bgmAlt"]:
                ALTS.append([(at - spec.get("_lead", 0)) / FPS, None, spec["bgmAlt"], spec.get("bgmAltVolume", 0.1)])
        line = {
            "from": int(at), "dur": frames, "text": text, "pose": resolve_pose(CHAR, spec.get("pose", default_pose))[0],
            "emote": resolve_pose(CHAR, spec.get("pose", default_pose))[1],
            "mouth": mouth_of(rms), "visual": None, "fx": spec.get("fx"), "stamp": spec.get("stamp"),
            "stampColor": spec.get("stampColor"), "silent": bool(spec.get("silent")),
        }
        lead0 = spec.get("_lead", 0)
        # 気持ちが変わったときの小さな効果音（驚き・困り・ひらめき…）。鳴らしすぎないよう自動音と同じ間隔制限
        mood = spec.get("pose", default_pose)
        if POSE_SFX and in_body[0] and mood != last_mood[0] and not spec.get("sfx") and not spec.get("silent") and mood in POSE_SFX:
            auto_sfx(POSE_SFX[mood], at - lead0, 0.6, 22)
        last_mood[0] = mood
        if spec.get("stamp"):
            add_sfx(spec.get("stampSfx", "surprise1"), at - lead0, 0.85, 22)
        if spec.get("fx") == "shake":
            add_sfx("shock1", at - lead0, 0.6, 24)
        if spec.get("sfx"):
            for it in spec["sfx"] if isinstance(spec["sfx"], list) else [spec["sfx"]]:
                if isinstance(it, dict):  # {"name": 効果音, "len": フレーム, "rel": 音量, "at": ずらし, "after": 声のあとに鳴らす}
                    a0 = at + frames if it.get("after") else at - lead0
                    add_sfx(it["name"], a0 + it.get("at", 0), it.get("rel", 0.85), it.get("len", 26))
                else:
                    add_sfx(it, at - lead0, 0.85, 26)
        return line, frames + gap

    # ---------- イントロ（文字カードを次々に） ----------
    if ep.get("intro"):
        sc = {"template": "intro", "from": t, "lines": [], "visuals": [], "cards": []}
        for i, c in enumerate(ep["intro"]):
            cf = t
            if c.get("say") or c.get("speak", True):
                ln, adv = make_line({"text": "", "say": c.get("say") or say_of(c["text"]), "pose": c.get("pose", "surprise"), "gap": 4, "_lead": LEAD,
                                     **{k: c[k] for k in ("speed", "pitch", "intonation", "bgmCut") if k in c}}, t + LEAD)
                sc["lines"].append(ln)
                dur = max(c.get("min", 36), adv + LEAD)
            else:
                dur = c.get("min", 45)
            add_sfx(c.get("sfx", ["text-impact1", "text-impact2", "sceneswitch1", "jean1"][i % 4]), cf, 0.85, 22)
            sc["cards"].append({
                "from": cf, "dur": dur, "text": c["text"], "sub": c.get("sub"), "pattern": c.get("pattern", "sunburst"),
                "color": c.get("color", "#FF7F6E"), "textColor": c.get("textColor", "#FFFFFF"), "pose": resolve_pose(CHAR, c.get("pose", "surprise"))[0], "emote": resolve_pose(CHAR, c.get("pose", "surprise"))[1],
                "image": c.get("image"), "clip": c.get("clip"), "clipStart": c.get("clipStart", 0), "clipLabel": c.get("clipLabel"), "clipPos": c.get("clipPos"),
            })
            t += dur
        sc["dur"] = t - sc["from"]
        scenes.append(sc)

    # ---------- タイトル ----------
    if ep.get("titleCard"):
        tc = ep["titleCard"]
        sc = {"template": "title", "from": t, "lines": [], "visuals": [], "title": tc.get("title", ep["title"]), "sub": tc.get("sub", ep.get("sub"))}
        add_sfx(tc.get("sfx", "jajean1"), t, 0.8, 30)
        if tc.get("say"):
            ln, adv = make_line({"text": tc.get("text", ""), "say": tc.get("say"), "pose": tc.get("pose", "cheer")}, t + 18)
            sc["lines"].append(ln)
            sc["dur"] = 18 + adv + tc.get("hold", 6)
        else:
            sc["dur"] = tc.get("hold", 60)
        t += sc["dur"]
        scenes.append(sc)

    chapter, theme = None, ep.get("theme", "mustard")
    for spec in ep["scenes"]:
        kind = spec.get("t", "side")
        if kind == "heading":
            in_body[0] = False
            chapter = {"num": spec["num"], "title": spec.get("short", re.sub(r"[{}\n]", "", spec["title"]))}
            theme = spec.get("theme", theme)
            sc = {"template": "heading", "from": t, "lines": [], "visuals": [], "num": spec["num"], "title": spec["title"], "theme": theme}
            add_sfx("machdash1", t - 6, 0.5, 14)
            add_sfx(spec.get("sfx", "title1"), t + 2, 0.75, 26)
            ln, adv = make_line({"text": spec.get("text", ""), "say": spec.get("say") or say_of(spec["title"]), "pose": spec.get("pose", "cheer"),
                                 **{k: spec[k] for k in ("bgmAlt", "bgmAltVolume", "bgmCut") if k in spec}}, t + 24)
            sc["lines"].append(ln)
            sc["dur"] = 24 + adv + 6
            t += sc["dur"]
            scenes.append(sc)
            continue

        template = {"side": "side", "bigtalk": "bigtalk", "outro": "outro"}[kind]
        in_body[0] = True
        sc = {"template": template, "from": t, "lines": [], "visuals": [], "chapter": chapter if template == "side" else None,
              "theme": spec.get("theme", theme), "bg": spec.get("bg"), "next": spec.get("next")}
        if template == "outro":
            add_sfx("machdash1", t - 6, 0.5, 14)
        t += 4
        cur = None
        for li, l in enumerate(spec["lines"]):
            t += l.get("pre", 0)  # 大事な一言の前の「間」
            n_sfx = len(sfx)
            v = l.get("visual")
            if v is not None and v is not False and "type" in v:
                prev_type = cur["type"] if cur is not None else None
                if cur is not None:
                    cur["to"] = t
                cur = {**v, "from": t, "to": None, "keys": []}
                if str(v.get("src", "")).endswith(".mp4"):
                    d = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(PUB / v["src"])]).strip())
                    cur["clipLen"] = int(d * FPS) - int(v.get("start", 0) * FPS)
                sc["visuals"].append(cur)
                # 同じ種類の図が続くときは効果音を鳴らさない（鳴らしすぎない）
                if v.get("sfx") or v["type"] != prev_type:
                    if v.get("sfx"):
                        add_sfx(v["sfx"], t, 0.9, 24)
                    else:
                        auto_sfx(SFX_ROLE.get(v["type"], "nyu1"), t, 0.9, 24)
            elif v is False and cur is not None:
                cur["to"] = t
                cur = None
            if cur is not None:
                key = {"at": t}
                for k in ("reveal", "active", "mark", "focus", "box", "note"):
                    if k in l:
                        key[k] = anchor(cur, k, l[k])
                prev = cur["keys"][-1] if cur["keys"] else {}
                # 前の状態を引き継ぐ（赤枠と吹き出しはその行だけ）
                for k in ("reveal", "active", "mark", "focus"):
                    if k not in key and k in prev:
                        key[k] = prev[k]
                if cur["keys"] and "reveal" in l and prev.get("reveal") is not None and l["reveal"] > prev["reveal"] and not l.get("sfx"):
                    auto_sfx("puyon1", t, 0.9)
                if "mark" in l and l["mark"] and l["mark"] not in ("line", "open") and l["mark"] != prev.get("mark"):
                    auto_sfx("correct1" if cur["type"] == "vs" else "stunned1", t, 0.9, 24)
                if l.get("box") and l.get("box") != prev.get("box"):
                    auto_sfx("cursor1", t + 8, 0.55, 14, gap=max(240, AUTO_GAP))
                cur["keys"].append(key)
            if l.get("silent") and cur is not None and "clipLen" in cur and "delay" not in cur:
                cur["delay"] = t - cur["from"]  # 声なしの行が始まったら動画を再生する
            # 効果音が鳴る行は、声を少し遅らせて頭がかぶらないようにする
            lead = l.get("lead", LEAD if (len(sfx) > n_sfx or l.get("stamp") or l.get("fx") == "shake" or l.get("sfx")) else 0)
            ln, adv = make_line({**l, "_lead": lead}, t + lead, "idle")
            ln["visual"] = (len(sc["visuals"]) - 1) if cur is not None else None
            sc["lines"].append(ln)
            t += adv + lead
        t += spec.get("tail", 8 if template != "outro" else 40)
        if cur is not None:
            cur["to"] = t
        sc["dur"] = t - sc["from"]
        scenes.append(sc)

    tl = {
        "id": ep_id, "title": ep["title"], "channel": ep.get("channel", ""), "fps": FPS, "width": 1920, "height": 1080,
        "durationInFrames": t, "character": ep.get("character", "konoha"), "scenes": scenes, "audio": audio, "sfx": sfx,
        "bgmCuts": merge_cuts(CUTS),
        "bgmAlts": [[round(a, 2), round(b if b is not None else t / FPS, 2), f, v] for a, b, f, v in ALTS],
    }
    (PUB / "timeline").mkdir(parents=True, exist_ok=True)
    (PUB / "timeline" / f"{ep_id}.json").write_text(json.dumps(tl, ensure_ascii=False), encoding="utf-8")
    LOG.append(f"[{ep_id}] {t} frames = {t / FPS:.1f}s, scenes {len(scenes)}, lines {len(audio)}, sfx {len(sfx)}")
    print(LOG[-1])
    return ep, tl


def bgm_bed(ep, tl, out: Path):
    b = ep.get("bgm")
    if not b:
        return None
    src = PUB / b["file"]
    total = tl["durationInFrames"] / FPS + 1
    d = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(src)]).strip())
    n = max(1, math.ceil(total / (d - 3)) + 1)
    inputs = []
    for _ in range(n):
        inputs += ["-i", str(src)]
    chain = "[0:a]"
    filt = []
    for i in range(1, n):
        o = f"[x{i}]"
        filt.append(f"{chain}[{i}:a]acrossfade=d=3:c1=tri:c2=tri{o}")
        chain = o
    # 別の曲に切りかえる区間は、もとの曲を0.4秒で下げて、終わったら0.5秒でもどす
    alts = tl.get("bgmAlts", [])
    # 続けて別の曲に切りかえるときは、そのあいだに元の曲がもどってこないよう区間をつなげる
    spans = []
    for a, e, _, _ in alts:
        if spans and a - spans[-1][1] < 0.8:
            spans[-1][1] = max(spans[-1][1], e)
        else:
            spans.append([a, e])
    mute = "".join(f"*(1-min(clip((t-{a})/0.4,0,1),clip(({e}+0.5-t)/0.5,0,1)))" for a, e in spans)
    mvol = f",volume='1{mute}':eval=frame" if mute else ""
    filt.append(f"{chain}atrim=0:{total:.2f},afade=t=in:d=1.0,afade=t=out:st={total - 2.5:.2f}:d=2.5,volume={b.get('volume', 0.1)}{mvol}[main]")
    mix = ["[main]"]
    for k, (a, e, f, v) in enumerate(alts):
        idx = n + k
        inputs += ["-stream_loop", "-1", "-i", str(PUB / f)]
        ln = e - a + 0.6
        ms = int(a * 1000)
        filt.append(f"[{idx}:a]atrim=0:{ln:.2f},asetpts=PTS-STARTPTS,afade=t=in:d=0.3,afade=t=out:st={ln - 0.6:.2f}:d=0.6,"
                    f"volume={v},adelay={ms}|{ms},apad=whole_dur={total:.2f}[alt{k}]")
        mix.append(f"[alt{k}]")
    env = ""
    for a, e in tl.get("bgmCuts", []):
        # a で0.12秒かけて消し、e のあと0.4秒かけて戻す（落ちこむ場面の「無音ブレイク」）
        env += f"*(1-min(clip((t-{a})/0.12,0,1),clip(({e}+0.4-t)/0.4,0,1)))"
    vol = f",volume='1{env}':eval=frame" if env else ""
    if len(mix) > 1:
        filt.append(f"{''.join(mix)}amix=inputs={len(mix)}:normalize=0:duration=first,atrim=0:{total:.2f}{vol}[bed]")
    else:
        filt.append(f"[main]anull{vol}[bed]")
    subprocess.run(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", *inputs, "-filter_complex", ";".join(filt), "-map", "[bed]", "-ar", "48000", "-ac", "2", str(out)], check=True)
    return out


def render(ep, tl, frames=None, remix=False):
    import time
    t0 = time.time()
    ep_id = tl["id"]
    outdir = ROOT / "out"
    outdir.mkdir(exist_ok=True)
    raw = outdir / f"{ep_id}-raw.mp4"
    cmd = ["npx", "remotion", "render", "src/index.ts", "Episode", str(raw), "--props", json.dumps({"id": ep_id, "tl": None}),
           f"--browser-executable={CHROME}", "--concurrency=4", "--crf=20", "--log=error"]
    if frames:
        cmd.append(f"--frames={frames}")
    if not (remix and raw.exists()):
        subprocess.run(cmd, cwd=ROOT, check=True)
    if frames:
        print("partial:", raw)
        return raw
    bed = bgm_bed(ep, tl, outdir / f"{ep_id}-bed.wav")
    mixed = outdir / f"{ep_id}-mix.wav"
    if bed:
        # BGM は声の帯域(1.5〜4kHz)を少し削り、声が出ている間は大きく下げる
        fc = ("[0:a]aresample=48000,asplit=2[v1][v2];"
              "[1:a]equalizer=f=2600:t=q:w=1.2:g=-5,equalizer=f=1500:t=q:w=1:g=-2,equalizer=f=3600:t=q:w=1:g=-3[eq];"
              "[eq][v2]sidechaincompress=threshold=0.015:ratio=7:attack=20:release=380:makeup=1[duck];"
              "[v1][duck]amix=inputs=2:normalize=0:duration=first[m]")
        subprocess.run(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-i", str(raw), "-i", str(bed), "-filter_complex", fc, "-map", "[m]", "-ar", "48000", str(mixed)], check=True)
    else:
        subprocess.run(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-i", str(raw), "-vn", "-ar", "48000", str(mixed)], check=True)
    # 1) 元の音量を測る → 2) 一定のゲインで -14 LUFS へ → 3) 192kHz でリミッター（True Peak 対策）
    #    loudnorm の自動モードはピークが残ることがあったので、ゲインは手計算にする
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(mixed), "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True)
    src_i = float(re.findall(r"I:\s+(-?[\d.]+) LUFS", r.stderr)[-1])
    final = outdir / f"{ep_id}.mp4"
    gain, lim = -14.0 - src_i + 0.4, 0.70
    for _ in range(3):
        af = (f"volume={gain:.2f}dB,aresample=192000,"
              f"alimiter=limit={lim}:attack=2:release=50:level=disabled:asc=1,aresample=48000")
        subprocess.run(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-i", str(raw), "-i", str(mixed), "-map", "0:v", "-map", "1:a",
                        "-c:v", "copy", "-af", af, "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart", str(final)], check=True)
        r = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(final), "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True)
        m = re.findall(r"I:\s+(-?[\d.]+) LUFS", r.stderr)
        tp = re.findall(r"Peak:\s+(-?[\d.]+) dBFS", r.stderr)
        if not tp or float(tp[-1]) <= -1.0:
            break
        lim = round(lim * 0.9, 3)
    done = f"done: out/{final.name}  loudness {m[-1] if m else '?'} LUFS  true peak {tp[-1] if tp else '?'} dBTP"
    el = int(time.time() - t0)
    lines = [f"$ python3 scripts/build.py {ep_id} --render", *LOG, done, f"書き出し時間 {el // 60}分{el % 60:02d}秒"]
    if remix:  # 音だけ作り直したときは、書き出し時間の行は前回のものを残す
        old = (outdir / f"{ep_id}-log.txt").read_text(encoding="utf-8").splitlines()
        lines = [l if not l.startswith("done:") else done for l in old] if old else lines
    (outdir / f"{ep_id}-log.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(done, f"({el // 60}m{el % 60:02d}s)")
    return final


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("id")
    ap.add_argument("--render", action="store_true")
    ap.add_argument("--frames")
    ap.add_argument("--remix", action="store_true", help="out/<id>-raw.mp4 を使い回して音だけ作り直す")
    a = ap.parse_args()
    ep, tl = build(a.id)
    if a.render or a.remix:
        render(ep, tl, a.frames, remix=a.remix)
