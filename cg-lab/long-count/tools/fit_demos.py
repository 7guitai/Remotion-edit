"""行の長さより実験映像が短い（最後で止まる）行を直す: まず速度を落とし（最低0.5倍、quiet はそのまま）、足りなければ終わりをのばす。script2.json を書きかえる"""
import json
from pathlib import Path
R = Path(__file__).resolve().parent.parent
S = json.load(open(R / "script2.json")); T = json.load(open(R / "data/timeline2.json"))
END = {"pasta": 19.95, "tissue": 16.45}
for l, t in zip(S["lines"], T["lines"]):
    d = l["demo"]
    if not d or d == "keep":
        continue
    dur = t["b"] - t["a"] + 0.15
    span = d["to"] - d["from"]
    if span / d.get("rate", 1) >= dur:
        continue
    if d.get("quiet"):
        d["rate"] = round(span / dur, 4)
    else:
        r = max(0.5, span / dur)
        if r < 1 and r > 0.85: r = 1.0
        d["rate"] = round(r, 3) if r < 1 else 1.0
        need = dur * d["rate"]
        if need > span:
            d["to"] = round(min(END[d["src"]], d["from"] + need), 3)
    print(l["id"], d)
json.dump(S, open(R / "script2.json", "w"), ensure_ascii=False, indent=1)
