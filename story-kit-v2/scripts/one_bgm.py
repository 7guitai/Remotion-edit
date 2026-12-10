#!/usr/bin/env python3
"""BGM を 1 曲だけにする（オーナーの決まり 2026-12-10「途中で変えたり止めたりすると不自然。テーマに合った 1 曲で」）。
使い方: python3 scripts/one_bgm.py <id> <bgm|bgm2|bgm3>  … その曲を最初から最後まで流し、切り替えと bgmMute を消す
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
eid, key = sys.argv[1], sys.argv[2]
p = ROOT / "src" / "episodes" / f"{eid}.json"
ep = json.loads(p.read_text())
ep["bgm"] = ep[key]
ep["bgmVolume"] = float(sys.argv[3]) if len(sys.argv) > 3 else 0.2
for k in ["bgm2", "bgm2At", "bgm2Volume", "bgm3", "bgm3At", "bgm3Volume"]:
    ep.pop(k, None)
for s in ep["slides"]:
    s.pop("bgmMute", None)
p.write_text(json.dumps(ep, ensure_ascii=False, indent=1) + "\n")
print(eid, "→", ep["bgm"]["title"], ep["bgmVolume"])
