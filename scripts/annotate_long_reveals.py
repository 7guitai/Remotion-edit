"""ロング台本の big / tex 画面に revealLine を付ける。
画面の主役の文字（答え）が、画面の最初の文ではなく後の文で初めて読まれるときは、
その文が始まるまで主役を伏せる（問いより先に答えを見せない）。
使い方: python3 scripts/annotate_long_reveals.py src/math-long/<id>.json
"""
import json, re, sys

p = sys.argv[1]
ep = json.load(open(p))
S = ep["slides"]
norm = lambda s: re.sub(r"[\s　、。,・]", "", s)
idx = [i for i, s in enumerate(S) if s.get("scene")] + [len(S)]
n = 0
for k in range(len(idx) - 1):
    i = idx[k]
    sc = S[i]["scene"]
    sc.pop("revealLine", None)
    if sc["type"] not in ("big", "tex"):
        continue
    key = norm(sc.get("main") or sc.get("caption") or "")
    if not key:
        continue
    js = [j for j in range(i, idx[k + 1]) if key in norm(S[j]["text"])]
    if js and js[0] > i:
        # 画面ごと答えの文へ移す（それまでは前の画面のまま。「？」だけの画面は表示ミスに見えるため使わない）
        if "scene" not in S[js[0]]:
            S[js[0]]["scene"] = S[i].pop("scene")
        n += 1
json.dump(ep, open(p, "w"), ensure_ascii=False, indent=1)
print("revealLine を付けた画面:", n)
