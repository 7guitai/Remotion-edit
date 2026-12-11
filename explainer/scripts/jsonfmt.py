#!/usr/bin/env python3
"""台本JSONを読みやすく整形する（短いものは1行、長いものは展開）。 python3 scripts/jsonfmt.py episodes/ep01.json"""
import json
import sys


def fmt(o, ind=0, width=96):
    pad = "  " * ind
    one = json.dumps(o, ensure_ascii=False)
    if len(one) + len(pad) <= width or not isinstance(o, (dict, list)) or not o:
        return one
    if isinstance(o, list):
        return "[\n" + ",\n".join(pad + "  " + fmt(x, ind + 1, width) for x in o) + "\n" + pad + "]"
    return "{\n" + ",\n".join(pad + "  " + json.dumps(k, ensure_ascii=False) + ": " + fmt(v, ind + 1, width - len(k) - 4) for k, v in o.items()) + "\n" + pad + "}"


def dump(o, path):
    with open(path, "w", encoding="utf-8") as f:
        f.write(fmt(o) + "\n")


if __name__ == "__main__":
    for p in sys.argv[1:]:
        dump(json.load(open(p, encoding="utf-8")), p)
