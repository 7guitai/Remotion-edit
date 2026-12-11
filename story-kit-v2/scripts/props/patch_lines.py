"""台本の行だけを差し替える（絵はそのまま）。
ops: ("set", n, text, speech[, speaker|None|"keep"]) / ("del", n) / ("ins", n, text, speech[, speaker])  n は元の1始まり番号。
ins は元の n 番の直後に、n 番の絵をコピーして入れる。"""
import copy, json, sys

def apply(path, ops):
    e = json.load(open(path))
    sl = e["slides"]
    base = list(sl)
    out = []
    dels = {o[1] for o in ops if o[0] == "del"}
    for i, s in enumerate(base, 1):
        s = copy.deepcopy(s)
        for o in ops:
            if o[0] == "set" and o[1] == i:
                fix(s, o)
        if i not in dels:
            out.append(s)
        for o in ops:
            if o[0] == "ins" and o[1] == i:
                t = copy.deepcopy(base[i - 1]); t.pop("se", None); t.pop("marks", None)
                fix(t, o); out.append(t)
    for s in out:
        for l in s.get("text", "").split("\n"):
            assert len(l) <= 10, l
    e["slides"] = out
    json.dump(e, open(path, "w"), ensure_ascii=False, indent=1)
    print(path, len(base), "->", len(out))

def fix(s, o):
    s["text"], s["speech"] = o[2], o[3]
    if len(o) > 4 and o[4] != "keep":
        if o[4] is None:
            s.pop("speaker", None); s.pop("pitch", None); s.pop("speed", None); s["cap"] = "navy"
        else:
            s["speaker"] = o[4]; s["cap"] = o[5] if len(o) > 5 else "green"
