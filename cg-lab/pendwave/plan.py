"""振り子の波（15本）の寸法・動き・音のタイミング。すべて解析的に決める（ループさせるため減衰なし）。

振り子 n (0..14) は LOOP 秒のあいだにちょうど N0+n 回振れる → LOOP 秒後に全員がそろって元に戻る。
周期 T_n = LOOP / (N0+n)、長さ（支点から玉の中心）L_n = g (T_n / 2π)^2。
角度 θ_n(t) = AMP cos(2π t / T_n)。θ が +AMP（手前右の端）になるたびに、そこに立てたチューブを軽く打つ。
"""
import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parent
EDIT = json.load(open(ROOT / "edit.json"))
FPS = EDIT["fps"]
LOOP = EDIT["duration"]          # 24 秒で1周
NP = 15
N0 = 18
G = 9.81
AMP = math.radians(20.0)
TABLE_Z = 0.75
BASE_H = 0.03                    # 台座の厚み
PITCH = 0.032                    # 振り子の間隔
RB = 0.015                       # 玉の半径
RT = 0.006                       # チューブの半径
ROW_Y = [(n - (NP - 1) / 2) * PITCH for n in range(NP)]

# G メジャー・ペンタトニック（どの組み合わせで鳴っても濁らない）。短い振り子ほど低い音
_PENTA = [0, 2, 4, 7, 9]
NOTES = [55 + 12 * (k // 5) + _PENTA[k % 5] for k in range(NP)]   # G3 … E6
NOTE_OF = [NOTES[NP - 1 - n] for n in range(NP)]                  # n=0（いちばん長い）が最高音


def period(n):
    return LOOP / (N0 + n)


def length(n):
    return G * (period(n) / (2 * math.pi)) ** 2


L_MAX = length(0)
PIVOT_Z = TABLE_Z + BASE_H + L_MAX + RB + 0.07   # 支点の高さ（いちばん長い振り子の玉の下に 7cm）


def theta(n, t):
    return AMP * math.cos(2 * math.pi * t / period(n))


def bob(n, t):
    """玉の中心（ローカル座標: x=振れる向き, y=列, z=高さ）"""
    L, a = length(n), theta(n, t)
    return (L * math.sin(a), ROW_Y[n], PIVOT_Z - L * math.cos(a))


def tube(n):
    """チューブ: 玉が +AMP の端で触れる位置に立てる。(x, y, 下端z, 上端z)"""
    L = length(n)
    x = L * math.sin(AMP) + (RB + RT) * math.cos(AMP) - 0.0008   # 少しだけ食い込ませる＝軽く当たる
    zc = PIVOT_Z - L * math.cos(AMP)
    return (x, ROW_Y[n], TABLE_Z + BASE_H, zc + 0.035)


def hz(note):
    return 440.0 * 2 ** ((note - 69) / 12)


def strikes(loops=1):
    """(t, n, k) : 振り子 n が k 回目にチューブを打つ時刻"""
    ev = []
    for n in range(NP):
        for k in range((N0 + n) * loops):
            ev.append((k * period(n), n, k % (N0 + n)))
    return sorted(ev)


if __name__ == "__main__":
    for n in range(NP):
        x, y, z0, z1 = tube(n)
        print(f"n={n:2d} T={period(n):.3f}s L={length(n)*100:5.1f}cm note={NOTE_OF[n]} {hz(NOTE_OF[n]):6.1f}Hz tube {100*(z1-z0):.1f}cm")
    print("pivot z", round(PIVOT_Z, 3), "strikes/loop", len(strikes()))
