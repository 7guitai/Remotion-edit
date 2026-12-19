"""配役の幅をチェックし、out/cast-log.json を作り直す（ちょこっと日和 v2・2026-12-10 追加）。

  .venv/bin/python scripts/check_cast.py <id> [--date 2026-12-13]   # 書き出し前に必ず（render.sh が自動で呼ぶ）
  .venv/bin/python scripts/check_cast.py --log                       # 公開順の配役一覧

オーナーの声：「使ってるイラストがいつも同じなので、もっと幅を持たせてほしい」（3 本続けて同じスーツの女性が主人公だった）。
エピソードの JSON に "cast" を書く：
  "cast": {"protagonist": "jii",            # 主人公の絵のファイル名の頭（jii_smile.png なら jii）
           "type": "elderly-man",           # 主人公の属性（下の TYPES から）
           "others": ["yome"],              # 相手役の絵の頭
           "firstFrame": "scene",           # 0 フレーム目の構図：scene（背景ごと・人物が何かしている）/ prop（物のアップ）/ two（2 ショット）/ face（顔のアップ）
           "thumbAt": 31.5,                 # サムネに使う秒（オチの物・和解の場面など。顔のアップ以外）
           "generated": ["rain_car.png"]}   # Gemini で作った絵（あれば）
決まり（違反なら終了コード 1）：
  1. 前後の日の回と主人公の絵が同じ → NG
  2. 前の日の回と主人公の属性（type）が同じ → NG
  3. 前の日の回と 0 フレーム目の構図が同じ → NG。face は 2 回に 1 回まで
  4. 主人公の絵がスライドで実際に使われていること、thumbAt があること
  5. 直近 4 回で同じ属性が 2 回以上 → 警告
"""
import argparse
import datetime as dt
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
EP = ROOT / "src" / "episodes"
LOG = ROOT / "out" / "cast-log.json"
UPL = ROOT / "out" / "uploads.json"
TYPES = ["woman-30s", "man-30s", "mother-30s", "father-30s", "teen-girl", "teen-boy", "man-50s", "woman-50s",
         "elderly-man", "elderly-woman", "child-girl", "child-boy"]
# cast を書く前に上げた回（2026-12-10〜12）は全部これ
LEGACY = {"protagonist": "dau", "type": "woman-30s", "others": [], "firstFrame": "face", "thumbAt": None}


def ep(eid):
    return json.loads((EP / f"{eid}.json").read_text(encoding="utf-8"))


def cast_of(eid):
    e = ep(eid)
    return e.get("cast") or dict(LEGACY, note="cast 未記入（旧作）")


def schedule():
    """公開日 → id（uploads.json の予約。取り下げた回 replacedBy 付きは除く）"""
    ups = json.loads(UPL.read_text()) if UPL.exists() else []
    return {u["publishAt"][:10]: u["id"] for u in ups if u.get("publishAt") and not u.get("unscheduled")}


def write_log(sched):
    rows = []
    for d in sorted(sched):
        c = cast_of(sched[d])
        rows.append({"date": d, "id": sched[d], **{k: c.get(k) for k in ("protagonist", "type", "others", "firstFrame", "thumbAt", "generated")}})
    LOG.parent.mkdir(exist_ok=True)
    LOG.write_text(json.dumps(rows, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    return rows


def check(eid, date):
    sched = schedule()
    sched = {d: i for d, i in sched.items() if i != eid}
    sched[date] = eid
    write_log(sched)
    me = cast_of(eid)
    errs, warns = [], []
    if "note" in me:
        errs.append('エピソードに "cast" がない（scripts/check_cast.py の説明を見て書く）')
    if me.get("type") not in TYPES:
        errs.append(f"type が一覧にない: {me.get('type')}  候補: {', '.join(TYPES)}")
    used = json.dumps(ep(eid)["slides"], ensure_ascii=False).replace('"hi/', '"').replace('"v3_props/', '"').replace('"v3_ir/', '"')
    if f'"{me["protagonist"]}_' not in used:
        errs.append(f"主人公の絵 {me['protagonist']}_*.png がスライドで使われていない")
    if not me.get("thumbAt"):
        errs.append("thumbAt（サムネの秒）がない")
    d0 = dt.date.fromisoformat(date)
    prev = sched.get((d0 - dt.timedelta(days=1)).isoformat())
    nxt = sched.get((d0 + dt.timedelta(days=1)).isoformat())
    for other, label in ((prev, "前の日"), (nxt, "次の日")):
        if not other:
            continue
        oc = cast_of(other)
        soft = warns if "note" in oc else errs  # 決まりより前の旧作（cast なし・作り直さない回）とは、絵が同じときだけ NG
        if oc["protagonist"] == me["protagonist"]:
            errs.append(f"{label}（{other}）と主人公の絵が同じ: {me['protagonist']}")
        if oc["type"] == me["type"]:
            soft.append(f"{label}（{other}）と主人公の属性が同じ: {me['type']}")
        if oc.get("firstFrame") == me.get("firstFrame"):
            soft.append(f"{label}（{other}）と 0 フレーム目の構図が同じ: {me.get('firstFrame')}")
    recent = [cast_of(sched[d])["type"] for d in sorted(sched) if d < date][-3:]
    if me["type"] in recent:
        warns.append(f"直近 4 回で {me['type']} が {recent.count(me['type']) + 1} 回")
    print(f"[cast] {eid} @ {date}: 主人公={me['protagonist']}（{me['type']}）0 フレーム目={me.get('firstFrame')} サムネ={me.get('thumbAt')}s")
    for w in warns:
        print("  警告:", w)
    for e in errs:
        print("  NG:", e)
    return not errs


def next_free(sched, eid):
    for d, i in sched.items():
        if i == eid:
            return d
    now = dt.datetime.now(dt.timezone(dt.timedelta(hours=9)))
    d = now.date() if now.hour < 18 else now.date() + dt.timedelta(days=1)
    while d.isoformat() in sched:
        d += dt.timedelta(days=1)
    return d.isoformat()


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("id", nargs="?")
    p.add_argument("--date", help="公開予定日 YYYY-MM-DD（省略で予約済みの日か次の空き日）")
    p.add_argument("--log", action="store_true")
    a = p.parse_args()
    if a.log or not a.id:
        for r in write_log(schedule()):
            print(r["date"], r["id"], r["protagonist"], r["type"], r["firstFrame"])
        sys.exit(0)
    ok = check(a.id, a.date or next_free(schedule(), a.id))
    sys.exit(0 if ok else 1)
