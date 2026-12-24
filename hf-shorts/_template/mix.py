"""声・BGM・効果音を mix.wav にまとめる（make.sh が呼ぶ）。時刻は scene.js と同じ s(行) / p(行, 息継ぎ) で書く"""
import sys; sys.path.insert(0, "../tools")
from sound import *

for i in (2, 3): air(s(i))                       # 場面の送り
tap(s(0) + 0.1); big(s(0) + 0.35); tap(p(0, 0) + 0.2)
grow(p(2, 0) + 0.05, last=pick, g=0.14); grow(p(2, 1) + 0.05, last=pick, g=0.14); grow(p(2, 2) + 0.05)
tap(s(3) + 0.2); big(s(3) + 1.0)
subscribe(s(4), p(4, 1), p(4, 3))
finish()
