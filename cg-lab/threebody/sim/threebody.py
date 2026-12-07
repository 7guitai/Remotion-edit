"""三体の重力シミュレーション（G=1）。高精度の DOP853 で解き、data/<name>.json に保存する。
  python3 sim/threebody.py            # ピタゴラスの三体問題・8の字・2体の楕円を計算
単位: 質量 = 太陽、長さ = 天文単位（AU）、時間 = 1年/(2π)（G=1 になる単位）。"""
import json, sys
from pathlib import Path
import numpy as np
from scipy.integrate import solve_ivp

ROOT = Path(__file__).resolve().parent.parent


def rhs(m):
    m = np.asarray(m, float)
    n = len(m)

    def f(t, y):
        p = y[:2 * n].reshape(n, 2)
        v = y[2 * n:]
        a = np.zeros((n, 2))
        for i in range(n):
            for j in range(n):
                if i != j:
                    d = p[j] - p[i]
                    a[i] += m[j] * d / np.linalg.norm(d) ** 3
        return np.concatenate([v, a.ravel()])
    return f


def energy(m, y):
    n = len(m)
    p = y[:2 * n].reshape(n, 2); v = y[2 * n:].reshape(n, 2)
    E = 0.5 * sum(m[i] * v[i] @ v[i] for i in range(n))
    for i in range(n):
        for j in range(i + 1, n):
            E -= m[i] * m[j] / np.linalg.norm(p[i] - p[j])
    return E


def run(m, p0, v0, T, rec=400):
    m = np.asarray(m, float)
    y0 = np.concatenate([np.ravel(p0), np.ravel(v0)])
    ts = np.linspace(0, T, int(T * rec) + 1)
    s = solve_ivp(rhs(m), (0, T), y0, method="DOP853", t_eval=ts, rtol=1e-13, atol=1e-15)
    n = len(m)
    P = s.y[:2 * n].T.reshape(-1, n, 2)
    V = s.y[2 * n:].T.reshape(-1, n, 2)
    e0, e1 = energy(m, s.y[:, 0]), energy(m, s.y[:, -1])
    print(f"steps {s.t.size} energy drift {abs((e1 - e0) / e0):.2e}")
    return ts, P, V


def save(name, m, ts, P, V):
    json.dump(dict(m=list(map(float, m)), rec=float(1 / (ts[1] - ts[0])), t=ts.round(6).tolist(),
                   p=np.round(P, 6).tolist(), v=np.round(V, 6).tolist()),
              open(ROOT / "data" / f"{name}.json", "w"))


if __name__ == "__main__":
    # ピタゴラスの三体問題（Burrau 1913）: 3-4-5 の直角三角形の頂点に、質量 3・4・5 を静止状態で置く
    m = [3, 4, 5]
    p0 = [[1, 3], [-2, -1], [1, -1]]
    ts, P, V = run(m, p0, np.zeros((3, 2)), 80)
    save("pyth", m, ts, P, V)
    # 8の字解（Chenciner & Montgomery 2000、初期値は Simó）
    x1 = [0.97000436, -0.24308753]
    v3 = [-0.93240737, -0.86473146]
    p0 = [x1, [-x1[0], -x1[1]], [0, 0]]
    v0 = [[-v3[0] / 2, -v3[1] / 2]] * 2 + [v3]
    ts, P, V = run([1, 1, 1], p0, v0, 6.3259 * 4.2)
    save("eight", [1, 1, 1], ts, P, V)
    # 2体: 質量 1 と 0.5、離心率 0.5 の楕円
    m = [1.0, 0.5]; M = sum(m); a = 1.6; e = 0.5
    r = a * (1 + e); vr = np.sqrt(M * (1 - e) / (a * (1 + e)))
    p0 = [[-m[1] / M * r, 0], [m[0] / M * r, 0]]
    v0 = [[0, -m[1] / M * vr], [0, m[0] / M * vr]]
    ts, P, V = run(m, p0, v0, 2 * np.pi * np.sqrt(a ** 3 / M) * 4)
    save("two", m, ts, P, V)
