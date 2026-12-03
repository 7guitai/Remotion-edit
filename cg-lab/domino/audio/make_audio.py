"""効果音・BGM・ナレーションを合成して audio/out/ に書き出す。

- 効果音: data/sim.json の接触イベント（MuJoCo）から、ドミノの大きさに応じた音程・余韻で合成
  （小さいドミノは高い「カチッ」、大きいドミノは低い「ドン」）。スローの再生カットでは音程も下げる。
- BGM: edit.json のカット割りに合わせて合成（静かな導入 → 連鎖で緊張 → 衝突直前の無音 → 解決）。
- ナレーション: audio/voice/*.wav を edit.json の時刻に配置。BGM はナレーション中に自動で下げる。

  python3 audio/make_audio.py
"""
import json
import math
from pathlib import Path

import numpy as np
import soundfile as sf
from scipy import signal

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "audio" / "out"
OUT.mkdir(parents=True, exist_ok=True)
SR = 48000
E = json.load(open(ROOT / "edit.json"))
SIM = json.load(open(ROOT / "data" / "sim.json"))
DUR = E["duration"]
NS = int(DUR * SR) + SR
CHAIN_OFF = E["chain_offset"]
DOM = SIM["dominoes"]
RNG = np.random.default_rng(7)
SHOT = {s["id"]: s for s in E["shots"]}


def buf():
    return np.zeros((NS, 2))


def add(dst, t, x, gain=1.0, pan=0.0):
    """dst の時刻 t に x（モノラルまたはステレオ）を足す"""
    i = int(t * SR)
    if i >= NS:
        return
    if x.ndim == 1:
        l, r = math.cos((pan + 1) * math.pi / 4), math.sin((pan + 1) * math.pi / 4)
        x = np.stack([x * l * 1.414, x * r * 1.414], axis=1)
    if i < 0:
        x = x[-i:]
        i = 0
    n = min(len(x), NS - i)
    dst[i:i + n] += x[:n] * gain


def env_exp(n, tau, attack=0.0015):
    t = np.arange(n) / SR
    a = np.clip(t / attack, 0, 1) if attack > 0 else 1.0
    return a * np.exp(-t / tau)


def bandnoise(n, lo, hi, order=2):
    x = RNG.standard_normal(n)
    sos = signal.butter(order, [lo, min(hi, SR / 2 - 100)], btype="band", fs=SR, output="sos")
    return signal.sosfilt(sos, x)


def lownoise(n, hi, order=2):
    x = RNG.standard_normal(n)
    sos = signal.butter(order, hi, btype="low", fs=SR, output="sos")
    return signal.sosfilt(sos, x)


# ------------------------------------------------------------------ 効果音
def domino_hit(h, strength, slow=1.0):
    """高さ h のドミノの衝突音。モード合成（板の固有振動）＋接触ノイズ＋大きいものは低音の胴鳴り"""
    s = h / DOM[0]["h"]
    f0 = 3600.0 * s ** -0.82 / slow
    tau = 0.018 * s ** 0.55 * slow
    n = int(SR * min(3.5, tau * 7 + 0.05))
    t = np.arange(n) / SR
    y = np.zeros(n)
    for ratio, amp, dec in ((1.0, 1.0, 1.0), (2.32, 0.55, 0.7), (3.87, 0.35, 0.5), (5.41, 0.22, 0.35), (7.1, 0.12, 0.25)):
        f = f0 * ratio * (1 + RNG.uniform(-0.015, 0.015))
        if f > SR / 2 - 500:
            continue
        y += amp * np.sin(2 * np.pi * f * t + RNG.uniform(0, 6.28)) * np.exp(-t / (tau * dec))
    # 接触の瞬間の「カッ」（明るさは大きさで下がる）
    cn = int(SR * 0.004 * slow * s ** 0.3) + 64
    hi = min(15000, 9000 * s ** -0.35 / slow)
    click = bandnoise(cn, max(80, hi * 0.15), hi) * env_exp(cn, 0.0012 * slow * s ** 0.3, 0.0002)
    y[:cn] += click * 0.9
    # 大きいドミノ: 低い胴鳴り
    if s > 12:
        bn = int(SR * 0.35 * slow)
        body = lownoise(bn, 260 / slow) * env_exp(bn, 0.07 * slow, 0.003) * min(1.0, (s - 12) / 40) * 2.5
        y[:bn] += body
    y /= np.max(np.abs(y)) + 1e-9
    return y * strength


def final_impact(slow=1.0):
    """700kg のドミノが床に倒れる音"""
    n = int(SR * 3.5 * slow)
    t = np.arange(n) / SR
    # 床を伝わる重低音（ピッチが落ちていく）
    f = 52 / slow * np.exp(-t / (1.2 * slow)) + 30 / slow
    sub = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / (0.9 * slow))
    # 胴鳴り
    body = lownoise(n, 220 / slow, 2) * env_exp(n, 0.22 * slow, 0.002)
    body /= np.max(np.abs(body))
    # 木の床を叩く「バン」
    crack = bandnoise(n, 600 / slow, 5000 / slow) * env_exp(n, 0.035 * slow, 0.0005)
    crack /= np.max(np.abs(crack))
    # 板のモード
    modes = domino_hit(DOM[-1]["h"], 1.0, slow)
    y = 1.0 * sub + 0.9 * body + 0.45 * crack
    y[:len(modes)] += 0.6 * modes[: len(y)]
    # 小さな跳ね返り（数回）
    for dt, g in ((0.11, 0.35), (0.19, 0.18), (0.26, 0.08)):
        k = int(dt * slow * SR)
        m = domino_hit(DOM[-1]["h"] * 0.8, g, slow)
        y[k:k + len(m)] += m[: max(0, len(y) - k)]
    return y / np.max(np.abs(y))


def glass_tick(strength=1.0):
    n = int(SR * 0.12)
    t = np.arange(n) / SR
    y = sum(a * np.sin(2 * np.pi * f * t) * np.exp(-t / d) for f, a, d in ((2900, 1, 0.03), (6150, 0.6, 0.018), (9400, 0.35, 0.01)))
    y += bandnoise(n, 3000, 14000) * env_exp(n, 0.002, 0.0001) * 0.5
    return y / np.max(np.abs(y)) * strength


def rolling(t0, t1, level, speed_fn):
    """ビー玉が床を転がる音"""
    n = int((t1 - t0) * SR)
    t = np.arange(n) / SR + t0
    x = bandnoise(n, 120, 2200, 2) * 0.6 + bandnoise(n, 2500, 7000, 2) * 0.15
    v = np.array([speed_fn(tt) for tt in t[::480]])
    v = np.interp(np.arange(n), np.arange(len(v)) * 480, v)
    # 木目を転がるゴロゴロ感（回転に合わせたゆらぎ）
    rot = 1 + 0.35 * np.sin(2 * np.pi * np.cumsum(v / (2 * np.pi * SIM["marble_r"])) / SR)
    fade = np.clip(np.minimum(np.arange(n), n - np.arange(n)) / (0.08 * SR), 0, 1)
    return x * v / 0.45 * rot * fade * level


def whoosh(dur=0.5, lo=300, hi=3000, rev=False):
    n = int(dur * SR)
    x = RNG.standard_normal(n)
    out = np.zeros(n)
    seg = 512
    for k in range(0, n, seg):
        u = k / n
        fc = lo * (hi / lo) ** (1 - u if rev else u)
        sos = signal.butter(2, [fc * 0.7, min(fc * 1.4, SR / 2 - 100)], btype="band", fs=SR, output="sos")
        out[k:k + seg] = signal.sosfilt(sos, x[k:k + seg])
    e = np.sin(np.linspace(0, np.pi, n)) ** 2
    return out * e / (np.max(np.abs(out * e)) + 1e-9)


def reverb_ir(rt60=0.9, n_sec=2.2, predelay=0.012, bright=0.6):
    n = int(n_sec * SR)
    t = np.arange(n) / SR
    ir = np.zeros((n, 2))
    for ch in range(2):
        x = RNG.standard_normal(n) * np.exp(-6.9 * t / rt60)
        # 時間とともに高域が減衰
        lp = signal.butter(1, 6000 * bright, fs=SR, output="sos")
        x = 0.5 * x + 0.5 * signal.sosfilt(lp, x)
        ir[:, ch] = x
    d = int(predelay * SR)
    ir = np.concatenate([np.zeros((d, 2)), ir])[:n]
    # 初期反射
    for dt, g in ((0.007, 0.5), (0.013, 0.35), (0.021, 0.25), (0.034, 0.18)):
        k = int(dt * SR)
        ir[k, 0] += g
        ir[int(k * 1.13), 1] += g
    return ir / np.sqrt(np.sum(ir ** 2) / 2)


def convolve_st(x, ir):
    out = np.zeros((len(x), 2))
    for ch in range(2):
        out[:, ch] = signal.fftconvolve(x[:, ch], ir[:, ch])[: len(x)]
    return out


def body_name_size(name):
    if name.startswith("d"):
        return DOM[int(name[1:])]["h"]
    return None


def mass(i):
    d = DOM[i]
    return 1200 * d["h"] * d["w"] * d["t"]


def sfx():
    dry = buf()
    ev = sorted(SIM["events"], key=lambda e: e["t"])
    imp_t = min(e["t"] for e in ev if {e["a"], e["b"]} == {"world", f"d{len(DOM)-1}"} and e["t"] > 1)
    hit0 = min(e["t"] for e in ev if {e["a"], e["b"]} == {"marble", "d0"})
    # 同じ組の細かい連続接触をまとめる
    merged, last = [], {}
    for e in ev:
        if e["v"] < 0.015 or e["t"] < 0.01:
            continue
        key = tuple(sorted((e["a"], e["b"])))
        if key in last and e["t"] - last[key]["t"] < 0.03:
            last[key]["peak"] = max(last[key]["peak"], e["peak"])
            last[key]["v"] = max(last[key]["v"], e["v"])
            continue
        m = dict(e)
        last[key] = m
        merged.append(m)
    emax = 0.5 * mass(len(DOM) - 1) * 3.5 ** 2

    def strength_of(e):
        ids = [int(n[1:]) for n in (e["a"], e["b"]) if n.startswith("d")]
        if not ids:
            return 0, None
        i = max(ids)
        en = 0.5 * mass(i) * e["v"] ** 2
        return (en / emax) ** 0.15, i

    def place(tv, e, slow=1.0, gain=1.0):
        if {e["a"], e["b"]} == {"world", f"d{len(DOM)-1}"} and abs(e["t"] - imp_t) < 0.05:
            return
        st, i = strength_of(e)
        if i is None or st < 0.02:
            return
        h = DOM[i]["h"]
        if "world" in (e["a"], e["b"]):
            h *= 0.85
        add(dry, tv, domino_hit(h, st * gain, slow), pan=RNG.uniform(-0.15, 0.15))

    D, Ef, F = SHOT["D_chain"], SHOT["E_final"], SHOT["F_replay"]
    for e in merged:
        tv = e["t"] + CHAIN_OFF
        if D["start"] <= tv < Ef["end"]:
            if "marble" in (e["a"], e["b"]):
                if "d0" in (e["a"], e["b"]):
                    add(dry, tv, glass_tick(0.25))
                continue
            place(tv, e)
        if F["sim_from"] <= e["t"] < F["sim_to"]:
            slow = (F["end"] - F["start"]) / (F["sim_to"] - F["sim_from"])
            tvs = F["start"] + (e["t"] - F["sim_from"]) * slow
            if "marble" not in (e["a"], e["b"]):
                place(tvs, e, slow=slow ** 0.6, gain=0.8)
    # 決定的な一撃
    tv_imp = imp_t + CHAIN_OFF
    add(dry, tv_imp, final_impact(1.0), 1.0)
    slow = (F["end"] - F["start"]) / (F["sim_to"] - F["sim_from"])
    tvs_imp = F["start"] + (imp_t - F["sim_from"]) * slow
    fi = final_impact(slow ** 0.6)
    fi *= np.clip((len(fi) / SR - np.arange(len(fi)) / SR) / 1.5, 0, 1) * np.exp(-np.arange(len(fi)) / SR / 2.5)
    add(dry, tvs_imp, fi, 0.85)
    # ビー玉の転がり
    def mspeed(tv):
        ts = tv - CHAIN_OFF
        return 0.45 if ts < hit0 else 0.19 * max(0.0, 1 - (ts - hit0) / 3.5)
    add(dry, D["start"], rolling(D["start"], hit0 + CHAIN_OFF, 0.05, mspeed))
    add(dry, hit0 + CHAIN_OFF + 0.01, rolling(hit0 + CHAIN_OFF + 0.01, hit0 + CHAIN_OFF + 2.5, 0.05, mspeed))
    # カットの切り替えに軽い風切り音
    add(dry, SHOT["A2_giant"]["start"] - 0.28, whoosh(0.5, 200, 2500), 0.05)
    add(dry, F["start"] - 0.35, whoosh(0.6, 3000, 250, rev=False), 0.06)
    add(dry, SHOT["G2_outro"]["start"] - 0.3, whoosh(0.6, 250, 1800), 0.035)
    # 部屋の空気感（ルームトーン）
    tone = lownoise(NS, 400, 1) * 0.0025
    dry[:, 0] += tone
    dry[:, 1] += np.roll(tone, 2000)
    wet = convolve_st(dry, reverb_ir(1.1, 2.6))
    return dry + 0.22 * wet, tv_imp, tvs_imp


# ------------------------------------------------------------------ BGM
def midi(n):
    return 440.0 * 2 ** ((n - 69) / 12)


def pluck(f, dur=1.4, bright=1.0):
    n = int(dur * SR)
    t = np.arange(n) / SR
    y = np.sin(2 * np.pi * f * t) * np.exp(-t / 0.55)
    y += 0.25 * bright * np.sin(2 * np.pi * f * 3.98 * t) * np.exp(-t / 0.08)  # マリンバ風の倍音
    y += 0.12 * np.sin(2 * np.pi * f * 2.0 * t) * np.exp(-t / 0.3)
    a = np.clip(t / 0.004, 0, 1)
    return y * a


def pad(notes, dur, att=1.2, rel=1.5, bright=1.0):
    n = int((dur + rel) * SR)
    t = np.arange(n) / SR
    y = np.zeros(n)
    for nn in notes:
        f = midi(nn)
        for det in (-0.004, 0.0, 0.0045):
            ph = RNG.uniform(0, 6.28)
            for h in range(1, 7):
                y += (1 / h ** 1.8) * np.sin(2 * np.pi * f * (1 + det) * h * t + ph * h) * (0.35 + 0.65 * bright ** h if h > 1 else 1)
    env = np.clip(t / att, 0, 1) * np.clip((dur + rel - t) / rel, 0, 1)
    lfo = 1 + 0.06 * np.sin(2 * np.pi * 0.25 * t)
    y = y * env * lfo
    return y / (len(notes) * 3)


def bass(f, dur):
    n = int(dur * SR)
    t = np.arange(n) / SR
    env = np.clip(t / 0.02, 0, 1) * np.clip((dur - t) / 0.3, 0, 1)
    return (np.sin(2 * np.pi * f * t) + 0.15 * np.sin(4 * np.pi * f * t)) * env


def music(tv_imp, tvs_imp):
    m = buf()
    bpm = 100
    beat = 60 / bpm
    bar = 4 * beat
    # 導入: Am9 - Fmaj7 - C(add9) - G6（各1小節）
    intro = [([57, 60, 64, 67, 71], 45), ([53, 57, 60, 64, 67], 41), ([48, 55, 60, 62, 64], 48), ([55, 59, 62, 64, 67], 43)]
    arp_pat = [0, 2, 1, 3, 2, 4, 3, 1]
    t = 0.0
    k = 0
    end_intro = SHOT["D_chain"]["start"]
    while t < end_intro - 0.01:
        notes, root = intro[k % 4]
        lv = min(1.0, 0.45 + t / 8)
        if t >= 2.0:
            add(m, t, pad([n - 12 for n in notes[:3]] + notes[1:3], bar, 1.0, 1.6), 0.11 * lv)
            add(m, t, bass(midi(root - 12), bar), 0.10 * lv)
        for j in range(8):
            tt = t + j * beat / 2
            if tt >= end_intro - 0.05:
                break
            nn = notes[arp_pat[j] % len(notes)] + 12
            add(m, tt, pluck(midi(nn), bright=0.8), 0.06 * lv * (1.0 if j % 2 == 0 else 0.75), pan=0.25 * math.sin(j))
        t += bar
        k += 1
    # 連鎖: E（属音）のドローン＋上昇していくライザー → 衝突の直前で無音
    t0, t1 = end_intro, tv_imp - 0.32
    n = int((t1 - t0) * SR)
    tt = np.arange(n) / SR
    u = tt / tt[-1]
    drone = np.zeros(n)
    for nn, g in ((40, 1.0), (52, 0.6), (59, 0.35), (64, 0.25)):
        drone += g * np.sin(2 * np.pi * midi(nn) * tt) * (1 + 0.3 * np.sin(2 * np.pi * 0.5 * tt))
    drone *= np.clip(tt / 1.5, 0, 1) * (0.5 + 0.8 * u ** 2)
    # 上昇するノイズのスウィープ
    sweep = np.zeros(n)
    x = RNG.standard_normal(n)
    seg = 1024
    for k2 in range(0, n, seg):
        fc = 200 * (6000 / 200) ** (k2 / n) ** 1.6
        sos = signal.butter(2, [fc * 0.8, min(fc * 1.25, SR / 2 - 100)], btype="band", fs=SR, output="sos")
        sweep[k2:k2 + seg] = signal.sosfilt(sos, x[k2:k2 + seg])
    sweep *= u ** 2.5 * 3.0
    # 上昇する和音のきらめき
    shimmer = np.zeros(n)
    for nn in (64, 71, 76):
        f = midi(nn) * 2 ** (u * 7 / 12)
        shimmer += np.sin(2 * np.pi * np.cumsum(f) / SR)
    shimmer *= u ** 3 * 0.4
    gate = np.clip((t1 - t0 - tt) / 0.03, 0, 1)  # 最後はスパッと切る
    add(m, t0, (0.07 * drone + 0.05 * sweep + 0.04 * shimmer) * gate)
    # 衝突後: 低い余韻（A）
    add(m, tv_imp + 0.4, pad([33, 45, 52], SHOT["G1_aerial"]["start"] - tv_imp, 2.0, 1.5, 0.6), 0.10)
    # 解決: F - G - Em7 - Am / F - G - Csus4 - C
    outro = [([53, 57, 60, 64], 41), ([55, 59, 62, 67], 43), ([52, 55, 59, 62], 40), ([57, 60, 64, 67], 45),
             ([53, 57, 60, 64, 67], 41), ([55, 59, 62, 65], 43), ([48, 53, 55, 60], 36), ([48, 52, 55, 60, 64], 36)]
    t = SHOT["G1_aerial"]["start"]
    for k, (notes, root) in enumerate(outro):
        last = k == len(outro) - 1
        d = bar * (2.2 if last else 1)
        add(m, t, pad([nn - 12 for nn in notes[:2]] + notes, d, 0.8, 2.5 if last else 1.4, 1.1), 0.12)
        add(m, t, bass(midi(root - 12), d), 0.11)
        for j in range(8 if not last else 3):
            tt2 = t + j * beat / 2
            nn = notes[arp_pat[j] % len(notes)] + 12 + (12 if j in (5,) else 0)
            add(m, tt2, pluck(midi(nn), 2.0, bright=1.0), 0.065 * (1.0 if j % 2 == 0 else 0.75), pan=0.3 * math.sin(j * 1.3))
        if last:
            add(m, t, pluck(midi(84), 3.0), 0.05)
        t += bar
    wet = convolve_st(m, reverb_ir(2.4, 4.0, 0.03, 0.4))
    out = 0.55 * m + 0.6 * wet
    # 最後をフェードアウト
    fe = int((DUR - 1.2) * SR)
    out[fe:] *= np.linspace(1, 0, NS - fe)[:, None] ** 2
    return out


# ------------------------------------------------------------------ ナレーション
def narration():
    v = buf()
    for item in E["narration"]:
        x, sr = sf.read(ROOT / "audio" / "voice" / f"{item['id']}.wav")
        if x.ndim > 1:
            x = x.mean(axis=1)
        if sr != SR:
            x = signal.resample_poly(x, SR, sr)
        # 声の存在感: 軽いハイパス＋プレゼンス
        x = signal.sosfilt(signal.butter(2, 90, "high", fs=SR, output="sos"), x)
        add(v, item["at"], x / (np.max(np.abs(x)) + 1e-9), 0.7)
    # ごく短い部屋の響きを足す
    wet = convolve_st(v, reverb_ir(0.35, 0.8, 0.005, 0.8))
    return v + 0.05 * wet


def duck_curve(v):
    e = np.abs(v).mean(axis=1)
    win = int(0.05 * SR)
    e = np.convolve(e, np.ones(win) / win, "same")
    e = np.clip(e / 0.05, 0, 1)
    # 立ち上がり速め・戻りゆっくり
    out = np.zeros_like(e)
    a_up, a_dn = 1 - math.exp(-1 / (0.03 * SR)), 1 - math.exp(-1 / (0.6 * SR))
    y = 0.0
    for i in range(0, len(e), 48):
        tgt = e[i]
        y += (tgt - y) * (1 - (1 - (a_up if tgt > y else a_dn)) ** 48)
        out[i:i + 48] = y
    return 1 - 0.6 * out


def main():
    s, tv_imp, tvs_imp = sfx()
    mu = music(tv_imp, tvs_imp)
    v = narration()
    mu *= 0.55 * duck_curve(v)[:, None]
    mix = v + mu + 0.9 * s
    # ソフトリミッター
    mix = np.tanh(mix * 1.1) / 1.1
    n = int(DUR * SR)
    for name, x in (("sfx", s), ("music", mu), ("narration", v), ("mix", mix)):
        sf.write(OUT / f"{name}.wav", x[:n].astype(np.float32), SR, subtype="FLOAT")
    print("impact at", round(tv_imp, 3), "replay impact at", round(tvs_imp, 3), "peak", float(np.max(np.abs(mix))))


if __name__ == "__main__":
    main()
