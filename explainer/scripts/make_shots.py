#!/usr/bin/env python3
"""「本物の画面」素材を作る（public/shots/）。台本ファイル・ターミナルのログ・声の波形・採点結果・切り抜き前後。
どれも実際のファイルやログから作る（作り物の数字は入れない）。
[data-anchor] を付けた場所の位置を public/shots/anchors.json に書き、台本の "focus": "@名前" / "box": "@名前" で使う。

  python3 scripts/make_shots.py ep01
"""
import html
import json
import re
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
PUB = ROOT / "public"
SHOTS = PUB / "shots"
TMP = ROOT / ".cache" / "shots"
W, H = 1170, 640  # screen 図の中身と同じ比率

sys.path.insert(0, str(ROOT / "scripts"))
from build import wav_info  # noqa: E402

FONTS = f"""
@font-face {{ font-family: R; src: url('file://{PUB}/fonts/MPLUSRounded1c-ExtraBold.ttf'); font-weight: 800; }}
@font-face {{ font-family: R; src: url('file://{PUB}/fonts/MPLUSRounded1c-Black.ttf'); font-weight: 900; }}
@font-face {{ font-family: R; src: url('file://{PUB}/fonts/MPLUSRounded1c-Bold.ttf'); font-weight: 700; }}
* {{ box-sizing: border-box; margin: 0; padding: 0; }}
html, body {{ width: {W}px; height: {H}px; overflow: hidden; }}
"""
MONO = "'JetBrains Mono', R, monospace"
E = html.escape


def page(name, body, css=""):
    TMP.mkdir(parents=True, exist_ok=True)
    p = TMP / f"{name}.html"
    p.write_text(f"<!doctype html><meta charset=utf-8><style>{FONTS}{css}</style><body>{body}</body>", encoding="utf-8")
    return {"key": f"shots/{name}.png", "html": str(p), "out": str(SHOTS / f"{name}.png"), "w": W, "h": H}


# ---------- ターミナル（実際のログ） ----------
def terminal(ep_id):
    log = ROOT / "out" / f"{ep_id}-log.txt"
    if log.exists():
        lines = [ln.rstrip() for ln in log.read_text(encoding="utf-8").splitlines() if ln.strip()]
    else:  # 初版のときの実際の出力
        lines = [f"$ python3 scripts/build.py {ep_id} --render", "[ep01] 4703 frames = 156.8s, scenes 16, lines 60, sfx 71",
                 "done: out/ep01.mp4  loudness -14.2 LUFS"]
    rows = []
    for ln in lines:
        a = ""
        if ln.startswith("$"):
            a, cls = "cmd", "cmd"
        elif ln.startswith("done"):
            a, cls = "done", "ok"
        elif ln.startswith("書き出し時間") or ln.startswith("time"):
            a, cls = "time", "ok"
        else:
            cls = "out"
        rows.append(f"<div class='ln {cls}'><span {'data-anchor=' + a if a else ''}>{E(ln)}</span></div>")
    css = f"""body {{ background: #1C1D24; font-family: {MONO}; color: #D8DAE5; padding: 26px 30px; }}
    .ln {{ font-size: 29px; line-height: 1.6; white-space: pre; }} .ln span {{ padding: 2px 6px; }}
    .cmd {{ color: #9BE3A6; font-weight: 700; }} .ok {{ color: #FFD978; font-weight: 700; }} .out {{ color: #C9CCDA; }}
    .cur {{ display: inline-block; width: 13px; height: 26px; background: #D8DAE5; vertical-align: middle; }}"""
    return page("terminal", "".join(rows) + "<div class='ln'><span>$ <i class='cur'></i></span></div>", css)


# ---------- 台本ファイル（エディタ風・本物の行番号） ----------
def code(ep_id, start_pat, n=21):
    src = (ROOT / "episodes" / f"{ep_id}.json").read_text(encoding="utf-8").splitlines()
    i0 = next(i for i, l in enumerate(src) if start_pat in l)
    i0 = max(0, i0 - 3)
    seg = src[i0:i0 + n]
    rows = []
    in_visual = False
    depth = 0
    for k, l in enumerate(seg):
        a = ""
        if '"text":' in l and not in_visual and not any("data-anchor=text" in r for r in rows):
            a = "text"
        elif '"pose":' in l and not in_visual and any("data-anchor=text" in r for r in rows) and not any('data-anchor=pose' in r for r in rows):
            a = "pose"
        if '"visual": {' in l and not in_visual and any('data-anchor=pose' in r for r in rows):
            in_visual, depth = True, 0
        if in_visual:
            a = "visual"
            depth += l.count("{") + l.count("[") - l.count("}") - l.count("]")
        lead = len(l) - len(l.lstrip())
        esc = E(l.lstrip())
        esc = re.sub(r'(&quot;[^&]*?&quot;)(\s*:)', r"<b class=k>\1</b>\2", esc)
        esc = re.sub(r'(:\s*|\[|,\s*|^\s*)(&quot;.*?&quot;)', r"\1<b class=s>\2</b>", esc)
        esc = re.sub(r'(:\s*)(-?\d+(?:\.\d+)?)', r"\1<b class=n>\2</b>", esc)
        rows.append(f"<div class=ln><i>{i0 + k + 1}</i><span>{' ' * lead}</span><span {'data-anchor=' + a if a else ''}>{esc}</span></div>")
        if in_visual and depth <= 0:
            in_visual = False
    css = f"""body {{ background: #1E1F26; font-family: {MONO}; color: #D8DAE5; padding: 18px 0; }}
    .ln {{ display: flex; font-size: 22.5px; line-height: 1.32; white-space: pre; }}
    .ln i {{ font-style: normal; width: 74px; text-align: right; padding-right: 22px; color: #6A6E80; flex-shrink: 0; }}
    .ln span {{ padding-right: 12px; }}
    b {{ font-weight: 400; }} .k {{ color: #8CC8FF; }} .s {{ color: #FFB98A; }} .n {{ color: #B5E8A0; }}"""
    return page("json", "".join(rows), css)


# ---------- 声の波形と口パク（実データ） ----------
def wave(ep_id, text_pat):
    tl = json.loads((PUB / "timeline" / f"{ep_id}.json").read_text(encoding="utf-8"))
    line = next(l for s in tl["scenes"] for l in s["lines"] if text_pat in l["text"])
    au = next(a for a in tl["audio"] if a["at"] == line["from"])
    dur, rms = wav_info(PUB / au["src"])
    mouth = line["mouth"]
    n = len(rms)
    peak = max(rms) or 1
    bw = 1060 / n
    bars = "".join(
        f"<div style='position:absolute;left:{i * bw:.1f}px;bottom:0;width:{max(1, bw - 2):.1f}px;height:{r / peak * 100:.1f}%;background:{'#FF9E5E' if r > peak * 0.13 else '#B9C3D6'};border-radius:3px 3px 0 0'></div>"
        for i, r in enumerate(rms))
    mo = "".join(
        f"<div style='position:absolute;left:{i * bw:.1f}px;top:0;width:{max(1, bw - 2):.1f}px;height:100%;background:{'#FF7F6E' if m == '1' else '#E4DED2'};border-radius:3px'></div>"
        for i, m in enumerate(mouth))
    thr = 13
    say = re.sub(r"[{}]", "", line["text"]).replace("\n", "")
    body = f"""
    <div class=hd>「{E(say)}」<small>{dur:.2f}秒 ＝ {n}フレーム（1フレーム＝1/30秒）</small></div>
    <div class=lab style='top:86px'>声の大きさ（1フレームごと）</div>
    <div class=box data-anchor=wave style='top:120px;height:250px'>
      <div style='position:absolute;inset:0'>{bars}</div>
      <div style='position:absolute;left:0;right:0;bottom:{thr}%;border-top:3px dashed #FF5A5A'></div>
      <div class=th style='bottom:calc({thr}% + 6px)'>この線より大きいと「口を開ける」</div>
    </div>
    <div class=lab style='top:404px'>口パク（<b style='color:#FF7F6E'>■</b> 開く　<b style='color:#B5AE9F'>■</b> 閉じる）※開いたら2フレームごとに開け閉め</div>
    <div class=box data-anchor=mouth style='top:440px;height:70px'>{mo}</div>
    <div class=ft>声：VOICEVOX 春日部つむぎ　/　数値は scripts/build.py が実際に測ったもの</div>"""
    css = """body { background: #FFFDF6; font-family: R; color: #3A3029; }
    .hd { position: absolute; left: 50px; top: 22px; font-size: 34px; font-weight: 900; }
    .hd small { font-size: 22px; font-weight: 800; color: #7A6E62; margin-left: 18px; }
    .lab { position: absolute; left: 54px; font-size: 22px; font-weight: 800; color: #5A4E44; }
    .box { position: absolute; left: 54px; width: 1060px; }
    .th { position: absolute; right: 8px; font-size: 28px; font-weight: 900; color: #FF5A5A; background: #FFFDF6; padding: 0 8px; }
    .ft { display: none; }
    .ft { position: absolute; left: 54px; bottom: 26px; font-size: 18px; font-weight: 700; color: #9A8E82; }"""
    return page("wave", body, css)


# ---------- Gemini の採点結果（実物の抜粋） ----------
def review(md_path, title):
    md = Path(md_path).read_text(encoding="utf-8")
    total = re.search(r"総合[:：]\s*([\d.]+)\s*/\s*10", md).group(1)
    items = re.findall(r"\*\*(\d)\.\s*(.+?)：([\d.]+)\s*/\s*10\*\*", md)
    def find(pat):
        m = re.search(pat, md)
        return m.group(0).replace("**", "") if m else ""
    q_bgm = find(r"\*\*BGMが大きすぎる\*\*[^。]*。")
    q_scr = find(r"\*\*実際にやっている画面[^。]*。")
    rows = "".join(
        f"<div class=it><span class=nm>{E(nm)}</span><span class=bar><i style='width:{float(sc) * 10}%;background:{'#FF7F6E' if float(sc) < 5 else '#F5B83D' if float(sc) < 7 else '#5DB873'}'></i></span><b>{sc}</b></div>"
        for _, nm, sc in items)
    body = f"""
    <div class=l>
      <div class=tt data-anchor=total><small>総合</small> {total}<small> / 10</small></div>
      {rows}
    </div>
    <div class=r>
      <div class=cap>指摘（原文から抜粋）</div>
      <div class=q data-anchor=bgm>{E(q_bgm)}</div>
      <div class=q data-anchor=screen>{E(q_scr)}</div>
      <div class=src>{E(title)}</div>
    </div>"""
    css = """body { background: #FFFFFF; font-family: R; color: #3A3029; display: flex; padding: 26px 34px; gap: 34px; }
    .l { width: 520px; } .r { flex: 1; display: flex; flex-direction: column; gap: 16px; }
    .tt { display: inline-block; font-size: 64px; font-weight: 900; color: #E2483B; padding: 0 14px; margin-bottom: 8px; }
    .tt small { font-size: 28px; color: #3A3029; }
    .it { display: flex; align-items: center; gap: 12px; font-size: 21px; font-weight: 800; margin: 9px 0; }
    .nm { width: 250px; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
    .bar { flex: 1; height: 20px; background: #EFEAE0; border-radius: 10px; overflow: hidden; } .bar i { display: block; height: 100%; }
    .it b { width: 44px; text-align: right; font-size: 24px; }
    .cap { font-size: 24px; font-weight: 900; color: #7A6E62; margin-top: 8px; }
    .q { font-size: 23px; font-weight: 800; line-height: 1.5; background: #FFF6E0; border-left: 8px solid #F5B83D; padding: 12px 16px; border-radius: 8px; }
    .src { display: none; }"""
    return page("review", body, css)


# ---------- 画像（切り抜き前後・顔のアップ・葉っぱ） ----------
def images():
    out = {}
    raw = Image.open("/mnt/project-files/newch/gen/chars/idle.png").convert("RGB")
    raw.save(SHOTS / "raw_green.png")
    cb = (212, 80, 812, 1010)  # 全身が入る範囲
    raw.crop(cb).save(SHOTS / "raw_green_crop.png")
    ch = PUB / "chars" / "konoha"
    Image.open(ch / "idle.png").convert("RGBA").crop(cb).save(SHOTS / "keyed_crop.png")
    for name, src in (("face_closed", "idle.png"), ("face_open", "idle_talk.png"), ("face_blink", "idle_blink.png")):
        im = Image.open(ch / src).convert("RGBA").crop((300, 170, 720, 500))
        im.save(SHOTS / f"{name}.png")
    # 切り抜き後の頭まわりを市松の上に（W:H の比率）
    keyed = Image.open(ch / "idle.png").convert("RGBA")
    cx, cy, cw = 512, 300, 760
    chh = int(cw * H / W)
    box = (cx - cw // 2, cy - chh // 2, cx + cw // 2, cy - chh // 2 + chh)
    crop = keyed.crop(box)
    bg = Image.new("RGBA", crop.size, (255, 255, 255, 255))
    a = np.zeros((crop.size[1], crop.size[0], 4), np.uint8)
    yy, xx = np.mgrid[0:crop.size[1], 0:crop.size[0]]
    chk = ((yy // 24 + xx // 24) % 2 == 0)
    a[..., :3] = np.where(chk[..., None], 232, 255)
    a[..., 3] = 255
    bg = Image.fromarray(a, "RGBA")
    bg.alpha_composite(crop)
    bg.resize((W * 2, H * 2), Image.LANCZOS).save(SHOTS / "leaf.png")
    # 葉っぱ（緑の画素）の位置
    c = np.asarray(crop).astype(int)
    g = (c[..., 1] > c[..., 0] + 4) & (c[..., 1] > c[..., 2] + 25) & (c[..., 3] > 250)
    ys, xs = np.nonzero(g)
    if len(xs) > 50:
        x0, x1 = np.percentile(xs, 3), np.percentile(xs, 97)
        y0, y1 = np.percentile(ys, 3), np.percentile(ys, 97)
        out["leaf"] = [float(v) for v in (x0 / crop.size[0], y0 / crop.size[1], (x1 - x0) / crop.size[0], (y1 - y0) / crop.size[1])]
    return {"shots/leaf.png": out}


def leaf_fail():
    """ふつうに「緑っぽい色」を全部消した失敗例と、今のやり方の成功例（葉っぱのまわりを拡大）"""
    raw = np.asarray(Image.open("/mnt/project-files/newch/gen/chars/idle.png").convert("RGB")).astype(int)
    r, g, b = raw[..., 0], raw[..., 1], raw[..., 2]
    naive = g > np.maximum(r, b) + 15
    bad = Image.fromarray(np.dstack([raw, np.where(naive, 0, 255)]).astype(np.uint8), "RGBA")
    good = Image.open(PUB / "chars" / "konoha" / "idle.png").convert("RGBA")
    box = (470, 150, 750, 360)

    def on_checker(img):
        c = img.crop(box)
        w, h = c.size
        yy, xx = np.mgrid[0:h, 0:w]
        chk = (yy // 8 + xx // 8) % 2 == 0
        bg = np.zeros((h, w, 4), np.uint8)
        bg[..., :3] = np.where(chk[..., None], 170, 250)
        bg[..., 3] = 255
        out = Image.fromarray(bg, "RGBA")
        out.alpha_composite(c)
        return out.resize((w * 3, h * 3), Image.LANCZOS)

    on_checker(bad).save(SHOTS / "leaf_naive.png")
    on_checker(good).save(SHOTS / "leaf_good.png")
    # 穴の位置（失敗例で消えた画素のうち、元が背景でない＝葉っぱの部分）
    gd = np.asarray(good).astype(int)
    leafpx = (gd[..., 1] > gd[..., 0] + 4) & (gd[..., 1] > gd[..., 2] + 25) & (gd[..., 3] > 250)
    hole = naive & leafpx
    sub = hole[box[1]:box[3], box[0]:box[2]]
    ys, xs = np.nonzero(sub)
    w, h = box[2] - box[0], box[3] - box[1]
    pad = 8
    x0, x1 = np.percentile(xs, 2) - pad, np.percentile(xs, 98) + pad
    y0, y1 = np.percentile(ys, 2) - pad, np.percentile(ys, 98) + pad
    return {"shots/leaf_naive.png": {"hole": [float(x0 / w), float(y0 / h), float((x1 - x0) / w), float((y1 - y0) / h)]}}


def clips():
    """ビフォーアフター用の実際の動画クリップ（音つき）: 最初のバージョンと3回目のバージョン"""
    src = Path("/mnt/project-files/newch/review")
    for name, f, ss, t in (("clip_v1", "ep01-v1-720p.mp4", 30.85, 2.45), ("clip_v1_intro", "ep01-v1-720p.mp4", 28.9, 4.5),
                           ("clip_v3", "ep01-v3-720p.mp4", 24.05, 4.83)):
        out = SHOTS / f"{name}.mp4"
        if out.exists() or not (src / f).exists():
            continue
        subprocess.run(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-ss", str(ss), "-t", str(t), "-i", str(src / f),
                        "-c:v", "libx264", "-crf", "18", "-preset", "fast", "-pix_fmt", "yuv420p", "-r", "30",
                        "-c:a", "aac", "-b:a", "192k", "-ar", "48000", str(out)], check=True)
    return {}


def studio_rec(sec=8.5):
    """Remotion Studio で再生しているところを録画（public/shots/studio_rec.mp4）"""
    import os
    import urllib.request
    try:
        urllib.request.urlopen("http://localhost:3123", timeout=3)
    except Exception:
        print("studio not running: skip")
        return {}
    tmp = TMP / "rec"
    subprocess.run(["rm", "-rf", str(tmp)])
    tmp.mkdir(parents=True)
    r = subprocess.run(["node", str(ROOT / "scripts" / "shots" / "studio_rec.js"), str(sec), str(tmp)], capture_output=True, text=True, check=True,
                       env={**os.environ, "NODE_PATH": subprocess.check_output(["npm", "root", "-g"], text=True).strip()})
    info = json.loads(r.stdout.strip().splitlines()[-1])
    subprocess.run(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-ss", f"{info['play'] + 0.3:.2f}", "-t", str(sec - 0.5), "-i", info["video"],
                    "-vf", "fps=30,scale=1600:900", "-c:v", "libx264", "-crf", "18", "-pix_fmt", "yuv420p", "-an", str(SHOTS / "studio_rec.mp4")], check=True)
    a = {"timeline": [0.0, 0.755, 1.0, 0.245], "preview": [0.27, 0.04, 0.66, 0.66]}
    return {"shots/studio_rec.mp4": a}


# ---------- ep02: チャンネル別の中央値（実データ） ----------
ANA = Path("/mnt/project-files/analysis/data")
GENRE = {"zatsugaku": ("物理", "#5AAEF0"), "chokotto": ("感動の話", "#FF7F6E"), "math": ("数学", "#5DB873"), "zundamon": ("AIニュース", "#A98BFF")}


def _snap():
    return json.loads((ANA / "snap-20261211-1530jst.json").read_text(encoding="utf-8"))


def medians():
    import statistics
    s = _snap()
    rows = []
    for ch in ("zatsugaku", "chokotto", "math", "zundamon"):
        vids = sorted([v for v in s[ch]["videos"] if v["privacy"] == "public" and 0 < v["dur"] <= 180], key=lambda v: v["publishedAt"], reverse=True)
        last = vids[:30]
        med = statistics.median([v["views"] for v in last])
        g, c = GENRE[ch]
        rows.append(f"<tr data-anchor=r_{ch}><td><i style='background:{c}'></i>{g}</td><td class=n>{len(vids)}本</td><td class=n>{len(last)}本</td><td class=m>{int(med + 0.5):,}<small>回</small></td></tr>")
    body = f"""<div class=hd>ショートの再生数　チャンネル別のまん中の値</div>
    <table><tr><th>ジャンル</th><th>公開ショート</th><th>集計した本数</th><th data-anchor=medcol>直近の再生数（中央値）</th></tr>{''.join(rows)}</table>
    <div class=ft>2026年12月11日 15:30 時点 / YouTube Data API で取得 / 3分以下の公開動画・新しい順に最大30本</div>"""
    css = """body { background: #FFFFFF; font-family: R; color: #3A3029; padding: 34px 44px; }
    .hd { font-size: 34px; font-weight: 900; margin-bottom: 22px; }
    table { width: 100%; border-collapse: collapse; font-size: 30px; font-weight: 800; }
    th { font-size: 22px; color: #7A6E62; text-align: left; padding: 8px 14px; border-bottom: 3px solid #E4DED2; }
    td { padding: 20px 14px; border-bottom: 2px solid #EFEAE0; }
    td i { display: inline-block; width: 22px; height: 22px; border-radius: 50%; margin-right: 14px; vertical-align: -2px; }
    .n { color: #6B5E52; } .m { font-size: 44px; font-weight: 900; color: #E2483B; } .m small { font-size: 24px; color: #3A3029; margin-left: 4px; }
    .ft { position: absolute; left: 44px; bottom: 24px; font-size: 18px; font-weight: 700; color: #9A8E82; }"""
    return page("ep02_medians", body, css)


def scatter():
    import math
    s = _snap()
    a = json.loads((ANA / "analytics-lifetime-thru-20261208.json").read_text(encoding="utf-8"))
    X0, X1, PW, PH, L, T = 0, 120, 930, 450, 120, 70
    lo, hi = math.log10(50), math.log10(12000)
    pts = []
    for ch in ("zatsugaku", "chokotto", "math", "zundamon"):
        sid = {v["id"]: v for v in s[ch]["videos"]}
        for r in a[ch]["rows"]:
            v = sid.get(r[0])
            if v and 0 < v["dur"] <= 180 and r[1] > 0:
                pts.append((min(r[4], X1), r[1], GENRE[ch][1]))
    px = lambda x: L + (x - X0) / (X1 - X0) * PW
    py = lambda y: T + PH - (math.log10(max(y, 50)) - lo) / (hi - lo) * PH
    dots = "".join(f"<circle cx='{px(x):.1f}' cy='{py(y):.1f}' r='7' fill='{c}' fill-opacity='0.75' stroke='#3A3029' stroke-width='1.5'/>" for x, y, c in pts)
    grid = ""
    for y in (100, 300, 1000, 3000, 10000):
        grid += f"<line x1='{L}' x2='{L + PW}' y1='{py(y):.1f}' y2='{py(y):.1f}' stroke='#EFEAE0' stroke-width='2'/><text x='{L - 12}' y='{py(y) + 8:.1f}' text-anchor='end'>{y:,}</text>"
    for x in (0, 20, 40, 60, 80, 100, 120):
        grid += f"<text x='{px(x):.1f}' y='{T + PH + 34}' text-anchor='middle'>{x}%</text>"
    line85 = f"<line x1='{px(85):.1f}' x2='{px(85):.1f}' y1='{T}' y2='{T + PH}' stroke='#E2483B' stroke-width='4' stroke-dasharray='10 8'/><text x='{px(85) + 10:.1f}' y='{T + 26}' fill='#E2483B' style='font-size:24px'>85%</text>"
    wall = f"<line x1='{L}' x2='{L + PW}' y1='{py(1200):.1f}' y2='{py(1200):.1f}' stroke='#3A3029' stroke-width='3' stroke-dasharray='4 6'/><text x='{L + 10}' y='{py(1200) - 10:.1f}' style='font-size:22px'>1,200回</text>"
    legend = "".join(f"<span><i style='background:{c}'></i>{g}</span>" for g, c in GENRE.values())
    n_hi = sum(1 for x, y, c in pts if y >= 3000)
    n_hi85 = sum(1 for x, y, c in pts if y >= 3000 and x >= 85)
    body = f"""<div class=hd>ショート{len(pts)}本：視聴維持率と再生数<div class=lg>{legend}</div></div>
    <svg width='{W}' height='{H}' style='position:absolute;left:0;top:0'>{grid}{wall}{line85}{dots}
    <text x='{L + PW / 2}' y='{T + PH + 72}' text-anchor='middle' style='font-size:24px'>視聴維持率（動画の何%まで見られたか）→</text>
    <text x='34' y='{T + PH / 2}' text-anchor='middle' transform='rotate(-90 34 {T + PH / 2})' style='font-size:24px'>再生数 →</text></svg>
    <div data-anchor=top style='position:absolute;left:{px(85) - 10:.0f}px;top:{T:.0f}px;width:{px(X1) - px(85) + 20:.0f}px;height:{py(2500) - T:.0f}px'></div>
    <div data-anchor=low style='position:absolute;left:{px(20):.0f}px;top:{py(1300):.0f}px;width:{px(56) - px(20):.0f}px;height:{py(150) - py(1300):.0f}px'></div>
    <div data-anchor=xaxis style='position:absolute;left:{L:.0f}px;top:{T + PH + 6:.0f}px;width:{PW:.0f}px;height:80px'></div>
    <div data-anchor=stall style='position:absolute;left:{px(85) - 10:.0f}px;top:{py(1800):.0f}px;width:{px(X1) - px(85) + 20:.0f}px;height:{py(700) - py(1800):.0f}px'></div>
    <div class=ft>再生数3,000回以上の{n_hi}本のうち{n_hi85}本が維持率85%以上 / YouTube Analytics（〜2026/12/8）</div>"""
    css = """body { background: #FFFFFF; font-family: R; color: #3A3029; }
    svg text { font-family: R; font-weight: 800; font-size: 20px; fill: #6B5E52; }
    .hd { position: absolute; left: 40px; top: 14px; right: 30px; font-size: 28px; font-weight: 900; display: flex; align-items: center; }
    .lg { margin-left: auto; display: flex; gap: 16px; font-size: 20px; font-weight: 800; }
    .lg i { display: inline-block; width: 16px; height: 16px; border-radius: 50%; margin-right: 6px; border: 1.5px solid #3A3029; }
    .ft { position: absolute; right: 30px; bottom: 6px; font-size: 17px; font-weight: 700; color: #9A8E82; }"""
    print(f"scatter: {len(pts)} pts, >=3000: {n_hi}, of which >=85%: {n_hi85}")
    return page("ep02_scatter", body, css)


# ---------- ep03: 初版で実際に見つかったミス（初版の画面そのもの） ----------
V1 = Path("/mnt/project-files/newch/review/ep01-v1-720p.mp4")


def v1_frame(name, t, anchors):
    """初版(720p)のフレームを書き出し、指定のピクセル範囲を anchor にする"""
    out = SHOTS / f"{name}.png"
    # 下の字幕の帯（初版の字幕）は切り落とす（本編の字幕と二重にならないように）
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(t), "-i", str(V1), "-frames:v", "1", "-vf", "crop=1280:600:0:0", str(out)], check=True)
    return {f"shots/{name}.png": {k: [x / 1280, y / 600, w / 1280, h / 600] for k, (x, y, w, h) in anchors.items()}}


def mistakes(md_path):
    md = Path(md_path).read_text(encoding="utf-8")
    sec = md[md.index("5. **レイアウト崩れ"):]
    sec = sec[:sec.index("6. **")]
    items = re.findall(r"- \*\*([^*]+)\*\*：(.+)", sec)
    keys = ["#コメント", "1文字だけ改行", "緑が見えない", "キャラが小さい", "立体っぽいアイコン"]  # 原文の要点（見出し用）
    rows = "".join(f"<div class=it data-anchor=m{i}><b>{E(t)}</b><i>{E(keys[i]) if i < len(keys) else ''}</i>"
                   f"<span>{E(x.replace('**', ''))}</span></div>" for i, (t, x) in enumerate(items))
    body = f"""<div class=hd>Geminiが見つけた{len(items)}つのミス<small>（指摘の原文つき）</small></div>{rows}
    <div class=ft>Gemini 4 Neon の採点より（この工作室の最初の動画・初版）</div>"""
    css = """body { background: #FFFFFF; font-family: R; color: #3A3029; padding: 28px 40px; }
    .hd { font-size: 34px; font-weight: 900; margin-bottom: 14px; } .hd small { font-size: 20px; color: #9A8E82; margin-left: 10px; }
    .it { display: flex; align-items: center; gap: 18px; padding: 10px 12px; border-bottom: 2px solid #EFEAE0; }
    .it b { flex-shrink: 0; width: 110px; color: #E2483B; font-weight: 900; font-size: 19px; line-height: 1.3; }
    .it i { flex-shrink: 0; width: 360px; font-style: normal; font-size: 38px; font-weight: 900; color: #2B2520;
            background: linear-gradient(transparent 52%, #FFE15A 52%, #FFE15A 92%, transparent 92%); }
    .it span { font-size: 19px; font-weight: 700; line-height: 1.45; color: #9A8E82; }
    .ft { position: absolute; left: 40px; bottom: 18px; font-size: 17px; font-weight: 700; color: #9A8E82; }"""
    return page("ep03_mistakes", body, css)


# ---------- 本物のコード（.py をそのまま、行番号つき） ----------
PY_KW = r"\b(def|return|if|else|elif|for|in|import|from|as|not|and|or|None|True|False|with|while|lambda)\b"


def _cut(l, limit=74):
    """画面の幅に入らない行は「…」で切る（全角は2文字分）"""
    w = 0
    for k, ch in enumerate(l):
        w += 1 if ord(ch) < 128 else 2
        if w > limit:
            return l[:k].rstrip() + " …"
    return l


def code_file(name, rel, start, end, marks, title=None, cmt="#"):
    src = (ROOT / rel).read_text(encoding="utf-8").splitlines()
    rows = []
    for i in range(start - 1, min(end, len(src))):
        l = _cut(src[i])
        lead = len(l) - len(l.lstrip())
        body = l.lstrip()
        cm = ""
        if cmt in body and not body.startswith(("'", '"')):
            k = body.index(cmt)
            body, cm = body[:k], body[k:]
        esc = E(body)
        esc = re.sub(r'(&quot;.*?&quot;|&#x27;.*?&#x27;)', r"<b class=s>\1</b>", esc)
        esc = re.sub(PY_KW, r"<b class=k>\1</b>", esc)
        esc = re.sub(r"(?<![\w.])(\d+(?:\.\d+)?)", r"<b class=n>\1</b>", esc)
        if cm:
            esc += f"<b class=c>{E(cm)}</b>"
        a = next((k for k, (x0, x1) in marks.items() if x0 <= i + 1 <= x1), None)
        rows.append(f"<div class=ln><i>{i + 1}</i><span>{' ' * lead}</span><span {'data-anchor=' + a if a else ''}>{esc}</span></div>")
    css = f"""body {{ background: #1E1F26; font-family: {MONO}; color: #D8DAE5; padding: 14px 0; }}
    .ln {{ display: flex; font-size: 23px; line-height: 1.36; white-space: pre; }}
    .ln i {{ font-style: normal; width: 64px; text-align: right; padding-right: 20px; color: #6A6E80; flex-shrink: 0; }}
    .ln span {{ padding-right: 10px; }}
    b {{ font-weight: 400; }} .k {{ color: #C792EA; }} .s {{ color: #FFB98A; }} .n {{ color: #B5E8A0; }} .c {{ color: #8FD18F; font-family: R; font-weight: 700; }}"""
    return page(name, "".join(rows), css)


# ---------- Claude Code に頼んだ文章（実物の抜粋） ----------
def prompt():
    msg = [
        ("（参考にした動画のURL）", ""),
        ("スキルを色々使ったり、調べて追加していいので、この動画を参考にして動画を生成できるように仕組みを整えてください。", ""),
        ("Gemini apiやcliを駆使して、素材もいっぱい作っていいよ。", ""),
        ("これは、既存のものとは別の新しいチャンネルのためのものです。チャンネルが伸びるように自由にやってください。", ""),
        ("できたら、動画をいくつか生成して、自分で評価してかいぜんして、8点を超えたら終わっていいよ。", "goal"),
    ]
    rows = "".join(f"<p {'data-anchor=' + a if a else ''}>{E(t)}</p>" for t, a in msg)
    body = f"""<div class=who>あなた → Claude Code</div><div class=bubble data-anchor=all>{rows}</div>
    <div class=ft>この工作室で実際に送った依頼文（一部）。台本・プログラム・素材づくり・採点は、ここから始まりました。</div>"""
    css = """body { background: #F4F1EA; font-family: R; color: #2F2A26; padding: 34px 50px; }
    .who { font-size: 22px; font-weight: 800; color: #8A7E72; margin-bottom: 10px; }
    .bubble { background: #FFFFFF; border: 3px solid #D9D1C3; border-radius: 22px; padding: 18px 28px; box-shadow: 0 6px 0 #00000010; }
    .bubble p { font-size: 29px; font-weight: 700; line-height: 1.55; margin: 6px 0; }
    .bubble p:first-child { color: #9A8E82; font-size: 24px; }
    .ft { display: none; }"""
    return page("prompt", body, css)


# ---------- ep01: Claude Code が採点を受けて直した記録（git log の実物） ----------
def gitlog():
    import datetime
    fmt = "%h%x09%ct%x09%s"
    out = subprocess.check_output(["git", "log", f"--format={fmt}", "--", "."], cwd=ROOT, text=True).strip().splitlines()
    # 採点（直す前の点数）と、コミットの要点（英語のメッセージを日本語に要約）
    before = {"v2": "5.2", "v3": "6.4", "v4": "6.8", "v5": "7.3", "v6": "7.4", "v7": "7.3", "v8": "7.5", "v9": "7.6", "v10": "7.7", "v11": "7.4"}
    gist = {"v2": "音量バランス・本物の画面・まばたき", "v3": "本物の作業画面・BGMの「間」・音割れ対策",
            "v4": "直す前と後の映像・編集画面の録画・口パク", "v5": "8点の話の回収・直した記録・費用の内訳",
            "v6": "文字の見切れ・読み間違い・効果音を減らす", "v7": "章ごとのBGM・ズームの見切れ・点数の発表",
            "v8": "声の読み・山場の間・終わり方", "v9": "読み間違い・グラフの数字・結論の言い切り",
            "v10": "声のアクセント・山場の声・効果音の種類", "v11": "終了画面の重なり・しょんぼり顔・結論"}
    rows = []
    for ln in reversed(out):
        h, ts, subj = ln.split("\t", 2)
        m = re.search(r"\b(v\d+)\b", subj)
        if not m or m.group(1) not in before or re.search(r"ep0[23]", subj):  # ep02/ep03 の直しは除く
            continue
        stat = subprocess.check_output(["git", "show", "--shortstat", "--format=", h, "--", "."], cwd=ROOT, text=True).strip()
        files = re.search(r"(\d+) files? changed", stat)
        ins = re.search(r"(\d+) insertions?", stat)
        t = datetime.datetime.fromtimestamp(int(ts), datetime.timezone(datetime.timedelta(hours=9)))
        rows.append((m.group(1), h, t.strftime("%m/%d %H:%M"), gist[m.group(1)], files.group(1) if files else "?", ins.group(1) if ins else "?", before[m.group(1)]))
    body = "<div class=hd>$ git log　<span>（Claude Code が採点を読んで直した記録・実物。要点は日本語に要約）</span></div>"
    for v, h, t, subj, nf, ni, sc in rows:
        # 点数はグラフで発表するので、ここでは出さない（先に見せるとネタバレになる）
        body += (f"<div class=row data-anchor=c_{v}><div class=vv>{v}</div>"
                 f"<div class=cm><div class=sj>{E(subj)}</div><div class=meta><b>{h}</b>　{t}　{nf}ファイル・+{ni}行</div></div></div>")
    css = """body { background: #1E1F26; font-family: R; color: #D8DAE5; padding: 22px 30px; }
    .hd { font-family: monospace; font-size: 28px; color: #8BE38B; margin-bottom: 8px; } .hd span { font-family: R; color: #A9ACBD; font-size: 22px; }
    .row { display: flex; gap: 16px; align-items: center; padding: 1px 6px; border-bottom: 2px solid #34364A; }
    .sc { width: 196px; flex-shrink: 0; white-space: nowrap; font-size: 44px; font-weight: 900; color: #FFB84D; } .sc small { font-size: 34px; color: #A9ACBD; margin-left: 6px; }
    .vv { width: 84px; flex-shrink: 0; font-family: monospace; font-size: 30px; font-weight: 700; color: #8BE38B; }
    .meta { font-size: 15px; color: #A9ACBD; margin-top: 0; line-height: 1.1; } .meta b { color: #FFD866; font-family: monospace; font-size: 16px; }
    .sj { font-size: 26px; font-weight: 800; line-height: 1.05; color: #F2F3F8; white-space: nowrap; }"""
    return page("gitlog", body, css)


# ---------- ep03: Gemini に動画と指示文を渡すコマンドと、返ってきた採点（ep01 v9 の実物の冒頭） ----------
def agy_term():
    src = (ROOT / "reviews" / "ep01-v9-score.md").read_text(encoding="utf-8").splitlines()
    total = next(l for l in src if l.startswith("総合"))
    items = [l for l in src if re.match(r"^\d\. ", l)][:8]
    fixes = [l for l in src if re.match(r"^\d\. ", l)][8:9]
    rows = ["<div class='ln cmd' data-anchor=cmd><span>$ agy-ask -f ep01-v9-720p.mp4 -f review-brief.md -t 900s \\<br>　　\"review-brief.md の指示どおりに、添付の動画を採点してください\"</span></div>",
            "<div class='ln dim'>（Gemini 4 Neon が動画を最後まで見て、聞いて、採点中…）</div>"]
    out = [f"<div class='ln ok'>{E(total.split('(')[0].strip())}</div>"]
    for l in items:
        name, sc = re.match(r"^\d\. (.+?) (\d+\.\d)", l).groups()
        out.append(f"<div class='ln out'>{E(l[:2])} {E(name)}：<b>{sc}</b></div>")
    for l in fixes:
        out.append(f"<div class='ln fix'>直し方 {E(l)}</div>")
    rows.append("<div data-anchor=out>" + "".join(out) + "</div>")
    css = f"""body {{ background: #1C1D24; font-family: R; color: #D8DAE5; padding: 20px 28px; }}
    .ln {{ font-size: 23px; line-height: 1.42; }} .cmd {{ font-family: {MONO}; color: #9BE3A6; font-weight: 700; font-size: 22px; margin-bottom: 6px; }}
    .dim {{ color: #8A8DA0; font-size: 20px; margin-bottom: 6px; }} .ok {{ color: #FFD978; font-weight: 900; font-size: 30px; }}
    .out {{ color: #C9CCDA; font-weight: 700; }} .out b {{ color: #FFD978; }} .fix {{ color: #FF9C8F; font-weight: 800; margin-top: 4px; font-size: 21px; white-space: normal; padding-right: 40px; }}"""
    return page("ep03_agy", "".join(rows), css)


# ---------- ep02: 壁をこえた8本（3,000回以上・維持率85%以上）をタイトルの一言で3つの型に分ける ----------
TOP8 = [  # (型, 動画ID, 短くしたタイトル)。数字はアナリティクス（12/8まで）から読む
    ("a", "_sTV4kkfHj4", "もし世界から摩擦が\n突然なくなったら？"), ("a", "7dMVwLAbdak", "積み木は、机の端から\nどこまではみ出せる？"),
    ("a", "hV-u1Hunpfo", "球を2つ重ねると、\n上の球が飛ぶ？"), ("a", "MBcV4_PH8P0", "地球に巻いたロープを\n1m伸ばすと？"),
    ("b", "o0xWox_C74A", "0.001度だけずらした\n3本の二重振り子"),
    ("c", "QstqnEYFmpc", "先輩の引き継ぎファイルが\n「白紙」だった"), ("c", "KCysXarOW0I", "バスが毎朝、同じ停留所で\n少し待つ理由"),
    ("c", "4Dx0dmD5vqg", "母が帰省の日だけ\nカレーを作らなくなった理由"),
]


def top8():
    import base64
    import urllib.request
    a = json.loads((ANA / "analytics-lifetime-thru-20261208.json").read_text(encoding="utf-8"))
    stat = {r[0]: (r[1], r[4]) for ch in a for r in a[ch]["rows"]}
    cache = TMP / "thumbs"
    cache.mkdir(parents=True, exist_ok=True)

    def thumb(vid):
        f = cache / f"{vid}.jpg"
        if not f.exists():
            for name in ("oardefault", "hqdefault"):
                try:
                    f.write_bytes(urllib.request.urlopen(f"https://i.ytimg.com/vi/{vid}/{name}.jpg", timeout=20).read())
                    break
                except Exception:
                    continue
        im = Image.open(f).convert("RGB")
        w, h = im.size
        tw = int(h * 9 / 16)  # 縦長に切り出す（横長サムネは真ん中）
        im = im.crop(((w - tw) // 2, 0, (w - tw) // 2 + tw, h)).resize((96, 170))
        out = cache / f"{vid}_s.jpg"
        im.save(out, quality=85)
        return "data:image/jpeg;base64," + base64.b64encode(out.read_bytes()).decode()

    groups = {"a": ("予想したくなる「問い」", "#5AAEF0"), "b": ("目を疑う「現象」", "#5DB873"), "c": ("理由が気になる「なぜ」", "#FF7F6E")}
    cols = ""
    for g, (name, color) in groups.items():
        items = ""
        for gg, vid, title in TOP8:
            if gg != g:
                continue
            v, ret = stat[vid]
            items += (f"<div class=it><img src='{thumb(vid)}'><div><div class=tt>{E(title).replace(chr(10), '<br>')}</div>"
                      f"<div class=st>{v:,}回・維持率{ret:.0f}%</div></div></div>")
        n = sum(1 for x in TOP8 if x[0] == g)
        cols += f"<div class=col data-anchor=t{g}><div class=gh style='background:{color}'>{name}<b>{n}本</b></div>{items}</div>"
    body = f"""<div class=hd>壁をこえた8本　<span>3,000回以上・維持率85%以上 / タイトルの一言で分けました</span></div><div class=row>{cols}</div>"""
    css = """body { background: #FFFFFF; font-family: R; color: #3A3029; padding: 22px 26px; }
    .hd { font-size: 32px; font-weight: 900; margin-bottom: 14px; } .hd span { font-size: 19px; font-weight: 700; color: #7A6E62; }
    .row { display: flex; gap: 16px; align-items: flex-start; }
    .col { width: 362px; border: 3px solid #E4DED2; border-radius: 16px; padding: 10px; }
    .gh { color: #FFFFFF; font-size: 22px; font-weight: 900; padding: 5px 12px; white-space: nowrap; border-radius: 10px; margin-bottom: 8px; display: flex; justify-content: space-between; }
    .gh b { font-size: 24px; }
    .it { display: flex; gap: 10px; align-items: center; margin-bottom: 5px; }
    .it img { width: 54px; height: 96px; border-radius: 8px; border: 2px solid #3A3029; object-fit: cover; flex-shrink: 0; }
    .tt { font-size: 20px; font-weight: 800; line-height: 1.2; } .st { font-size: 16px; font-weight: 700; color: #E2483B; margin-top: 3px; }"""
    return page("ep02_top8", body, css)


# ---------- ep02: AI への台本の頼み方（実物の一部。チャンネル名は出さない） ----------
def rule_doc():
    src = Path("/mnt/project-files/chokotto/gemini/script-request.md").read_text(encoding="utf-8").splitlines()
    i = next(k for k, l in enumerate(src) if l.startswith("### 話の型"))
    rows = [("<b class=h>" + E(src[i].lstrip("# ")) + "</b>", "")]
    for l in [x for x in src[i + 1:i + 8] if x.strip()][:3]:
        t = E(l).replace("**", "")
        rows.append((t, "r" + l[0] if l[:1].isdigit() else ""))
    body = "<div class=doc>" + "".join(f"<p {'data-anchor=' + a if a else ''}>{t}</p>" for t, a in rows) + "</div>"
    # 縮小表示でも読めるよう、ルールは3つに絞って大きく
    css = """body { background: #FFFFFF; font-family: R; color: #2F2A26; padding: 22px 36px; line-break: strict; }
    .doc p { font-size: 39px; font-weight: 700; line-height: 1.36; margin: 0 0 12px; } .h { font-size: 36px; font-weight: 900; }"""
    return page("ep02_rule", body, css)


# ---------- ep03: Gemini に渡している採点の指示文（review-brief.md の実物） ----------
def brief():
    src = Path("/mnt/project-files/newch/review/review-brief.md").read_text(encoding="utf-8").splitlines()
    rows = []
    items = [l for l in src if re.match(r"^\d\. ", l)]
    done_items = False
    for l in src:
        if not l.strip():
            continue
        if re.match(r"^\d\. ", l):
            if not done_items:
                rows.append(("<span class=dim>" + E(" / ".join(x[3:] for x in items[:4])) + "<br>" + E(" / ".join(x[3:] for x in items[4:])) + "</span>", "list"))
                done_items = True
            continue
        a = "time" if "mm:ss" in l else "strict" if "甘くしないで" in l else "items" if "8項目" in l else "first" if "1行目" in l else ""
        rows.append((E(l), a))
    body = "<div class=doc>" + "".join(f"<p {'data-anchor=' + a if a else ''}>{t}</p>" for t, a in rows) + "</div>"
    # 2段組みにして、1行ずつ拡大しても読めるようにする
    css = """body { background: #FFFFFF; font-family: R; color: #2F2A26; padding: 20px 30px; }
    .doc { column-count: 2; column-gap: 40px; column-rule: 2px solid #EEE8DD; height: 596px; column-fill: auto; }
    .doc p { font-size: 20px; font-weight: 700; line-height: 1.38; margin: 0 0 9px; break-inside: avoid; }
    .dim { color: #7A6E62; font-size: 18px; }"""
    return page("brief", body, css)


def shorts_clips():
    """実際に公開したショートの冒頭（音つき）"""
    # 一番最後の患者は 3.70秒（「30歳 会社を辞めた」の文末、字幕が切りかわる所）まで。引用らしく低音を切って少し小さく、頭とおしりをフェード
    for name, f, t in (("short_ichiban", "/mnt/project-files/chokotto/v4/1211-1900-ichiban-saigo.mp4", 3.70),
                       ("short_haken", "/mnt/project-files/chokotto/v5/1211-1940-haken-v12.mp4", 3.6)):
        out = SHOTS / f"{name}.mp4"
        if out.exists() or not Path(f).exists():
            continue
        subprocess.run(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-i", f, "-t", str(t), "-vf", "scale=540:960,fps=30",
                        "-af", f"highpass=f=180,volume=0.8,afade=t=in:st=0:d=0.12,afade=t=out:st={t - 0.25:.2f}:d=0.25",
                        "-c:v", "libx264", "-crf", "19", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", str(out)], check=True)
    return {}


def wrap_zoom():
    """ep03 冒頭カード用：初版の「決め / る」1文字改行に寄って赤枠（16:9）"""
    from PIL import Image, ImageDraw
    src = SHOTS / "ep03_v1_steps.png"
    if not src.exists():
        return {}
    im = Image.open(src).convert("RGB")
    W0, H0 = im.size
    a = json.loads((SHOTS / "anchors.json").read_text(encoding="utf-8"))["shots/ep03_v1_steps.png"]["wrap"]
    bx, by, bw, bh = a[0] * W0, a[1] * H0, a[2] * W0, a[3] * H0
    cw = int(bw * 1.15); ch = int(cw * 9 / 16)
    x0 = int(min(max(0, bx + bw / 2 - cw / 2), W0 - cw)); y0 = int(min(max(0, by + bh / 2 - ch / 2), H0 - ch))
    crop = im.crop((x0, y0, x0 + cw, y0 + ch)).resize((1040, 585), Image.LANCZOS)
    k = 1040 / cw
    d = ImageDraw.Draw(crop)
    d.rounded_rectangle([(bx - x0) * k - 8, (by - y0) * k - 8, (bx - x0 + bw) * k + 8, (by - y0 + bh) * k + 8], 14, outline="#E2483B", width=9)
    crop.save(SHOTS / "ep03_wrap_zoom.png")
    return {}


# ---------- Remotion Studio の実際の画面（studio を起動しているときだけ） ----------
def studio(sec=26):
    import urllib.request
    try:
        urllib.request.urlopen("http://localhost:3123", timeout=3)
    except Exception:
        print("studio not running: skip (npx remotion studio src/index.ts --port=3123)")
        return {}
    out = SHOTS / "studio.png"
    subprocess.run(["node", str(ROOT / "scripts" / "shots" / "studio.js"), str(sec), str(out)], check=True,
                   env={**__import__("os").environ, "NODE_PATH": subprocess.check_output(["npm", "root", "-g"], text=True).strip()})
    # 1600x900 の画面: 下がタイムライン、中央上がプレビュー
    return {"shots/studio.png": {"timeline": [0.0, 0.755, 1.0, 0.245], "preview": [0.27, 0.04, 0.66, 0.66]}}


def main(ep_id):
    SHOTS.mkdir(parents=True, exist_ok=True)
    if ep_id == "ep01":
        jobs = [terminal(ep_id), code(ep_id, '"text": "使った道具は'), wave(ep_id, "使った道具は"),
                review(ROOT / "reviews" / "ep01-v1-score.md", "Gemini 4 Neon による ep01 初版の採点（reviews/ep01-v1-score.md）"),
                prompt(), gitlog(), brief(),
                code_file("code_key", "scripts/key_sprites.py", 20, 39, {"thr": (29, 31), "green": (23, 24)}),
                code_file("code_talk", "scripts/make_talk.py", 27, 45, {"erase": (29, 33), "draw": (43, 45)}),
                code_file("code_blink", "scripts/make_blink.py", 58, 70, {"fill": (63, 64), "line": (65, 69)}),
                code_file("code_icon", "src/visuals/svgIcons.tsx", 3, 21, {"cm": (3, 3), "width": (4, 6)}, cmt="//")]
    elif ep_id == "ep02":
        jobs = [medians(), scatter(), rule_doc(), top8()]
    elif ep_id == "ep03":
        jobs = [brief(), agy_term(), mistakes(ROOT / "reviews" / "ep01-v1-score.md"),
                review(ROOT / "reviews" / "ep01-v1-score.md", "Gemini 4 Neon による ep01 初版の採点（reviews/ep01-v1-score.md）")]
    else:
        jobs = []
    jp = TMP / "jobs.json"
    jp.write_text(json.dumps(jobs), encoding="utf-8")
    r = subprocess.run(["node", str(ROOT / "scripts" / "shots" / "snap.js"), str(jp)], capture_output=True, text=True, cwd=ROOT)
    if r.returncode:
        print(r.stderr)
        sys.exit(1)
    anchors = json.loads(r.stdout)
    if ep_id == "ep01":
        anchors.update(images())
        anchors.update(leaf_fail())
        anchors.update(clips())
        anchors.update(studio())
        if "--rec" in sys.argv:
            anchors.update(studio_rec())
    if ep_id in ("ep02", "ep03"):
        anchors.update(shorts_clips())
    if ep_id == "ep03":
        anchors.update(v1_frame("ep03_v1_json", 50, {"comment": (66, 226, 290, 58)}))
        anchors.update(v1_frame("ep03_v1_steps", 71.5, {"wrap": (226, 356, 620, 110), "icon": (136, 270, 70, 80)}))
        (SHOTS / "anchors.json").write_text(json.dumps({**json.loads((SHOTS / "anchors.json").read_text(encoding="utf-8")), **anchors}, ensure_ascii=False, indent=1), encoding="utf-8")
        wrap_zoom()
    ap = SHOTS / "anchors.json"
    old = json.loads(ap.read_text(encoding="utf-8")) if ap.exists() else {}
    old.update(anchors)
    ap.write_text(json.dumps(old, ensure_ascii=False, indent=1), encoding="utf-8")
    for k, v in anchors.items():
        print(k, {n: [round(x, 3) for x in b] for n, b in v.items()})


if __name__ == "__main__":
    main(sys.argv[1])
