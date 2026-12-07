"""効果音・BGM・ナレーションを合成して audio/out/ に書き出す。

- 効果音: plan.events()（MuJoCo の接触イベント＋手付けの押し出し・積み上げ）から合成。
  積み木の音は 20×6×3cm のメープル材の曲げ振動（自由端の梁: 1 : 2.76 : 5.40 : 8.93）で作る。
- BGM: edit.json のカット割りに合わせて合成（実験 → 積み上げで高まる → 解決 → 崩れる直前に無音 → オチ）。
- ナレーション: audio/voice/*.wav を edit.json の時刻に配置。BGM はナレーション中に自動で下げる。

  python3 audio/make_audio.py
"""
import json
import math
import sys
from pathlib import Path

import numpy as np
import soundfile as sf
from scipy import signal

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import plan  # noqa: E402

OUT = ROOT / "audio" / "out"
OUT.mkdir(parents=True, exist_ok=True)
SR = 48000
E = plan.EDIT
DUR = E["duration"]
NS = int(DUR * SR) + SR
RNG = np.random.default_rng(11)
SHOT = plan.SHOTS


def buf():
    return np.zeros((NS, 2))


def add(dst, t, x, gain=1.0, pan=0.0):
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
F_BLOCK = 3240.0   # 20cm メープル材（厚さ 3cm 方向の曲げ）の1次モード


def block_modes(strength, detune=0.0, damp=1.0):
    """積み木そのものの「コッ」。曲げ2方向（厚さ・幅）とねじれ"""
    n = int(SR * 0.16)
    t = np.arange(n) / SR
    y = np.zeros(n)
    f0 = F_BLOCK * (1 + detune)
    modes = [(1.0, 1.0, 0.030), (2.76, 0.55, 0.018), (5.40, 0.28, 0.010), (8.93, 0.12, 0.006),
             (0.52, 0.35, 0.026), (1.43, 0.3, 0.02)]   # 後ろ2つ: 幅方向の曲げ・ねじれ
    for ratio, amp, tau in modes:
        f = f0 * ratio * (1 + RNG.uniform(-0.01, 0.01))
        if f > SR / 2 - 800:
            continue
        y += amp * np.sin(2 * np.pi * f * t + RNG.uniform(0, 6.28)) * np.exp(-t / (tau * damp))
    cn = 160
    y[:cn] += bandnoise(cn, 1500, 14000) * env_exp(cn, 0.0007, 0.0001) * 1.2
    return y / (np.max(np.abs(y)) + 1e-9) * strength


def table_knock(strength):
    """机の天板に当たる音（積み木＋天板の胴鳴り）"""
    y = block_modes(1.0, RNG.uniform(-0.03, 0.03))
    n = int(SR * 0.35)
    t = np.arange(n) / SR
    body = sum(a * np.sin(2 * np.pi * f * t) * np.exp(-t / d) for f, a, d in ((182, 1.0, 0.07), (311, 0.6, 0.05), (527, 0.35, 0.035)))
    body += lownoise(n, 700) * env_exp(n, 0.02, 0.001) * 3
    out = np.zeros(n)
    out[:len(y)] += 0.8 * y
    out += 0.5 * body / (np.max(np.abs(body)) + 1e-9)
    return out / np.max(np.abs(out)) * strength


def floor_hit(strength):
    """フローリングに落ちる音: 低い「ドッ」＋積み木の響き"""
    n = int(SR * 0.6)
    t = np.arange(n) / SR
    thump = lownoise(n, 260, 2) * env_exp(n, 0.045, 0.0015)
    thump /= np.max(np.abs(thump)) + 1e-9
    boom = np.sin(2 * np.pi * (95 * np.exp(-t / 0.15) + 55) * t) * np.exp(-t / 0.09)
    crack = bandnoise(n, 900, 9000) * env_exp(n, 0.006, 0.0003)
    crack /= np.max(np.abs(crack)) + 1e-9
    y = 0.9 * thump + 0.7 * boom + 0.35 * crack
    bm = block_modes(1.0, RNG.uniform(-0.04, 0.02), damp=1.4)
    y[:len(bm)] += 0.65 * bm
    return y / np.max(np.abs(y)) * strength


def pencil_tap(strength):
    n = int(SR * 0.04)
    t = np.arange(n) / SR
    y = bandnoise(n, 2500, 12000) * env_exp(n, 0.0015, 0.0001)
    y += 0.4 * np.sin(2 * np.pi * 4100 * t) * np.exp(-t / 0.006)
    return y / np.max(np.abs(y)) * strength


def slide(dur, nblocks):
    """木が机の上を滑る「スー」: 摩擦のざらつき（細かい粒）をノイズで"""
    n = int(dur * SR)
    t = np.arange(n) / SR
    x = bandnoise(n, 350, 4200, 2) * 0.6 + bandnoise(n, 4200, 11000, 2) * 0.15
    grains = np.abs(lownoise(n, 60, 1))
    grains /= np.max(grains) + 1e-9
    # 速度の形（smoothstep の微分）
    u = t / max(1e-6, dur)
    speed = 6 * u * (1 - u)
    y = x * (0.4 + 0.6 * grains) * speed
    return y / (np.max(np.abs(y)) + 1e-9) * (0.5 + 0.15 * nblocks)


def whoosh(dur=0.5, lo=300, hi=3000):
    n = int(dur * SR)
    x = RNG.standard_normal(n)
    out = np.zeros(n)
    seg = 512
    for k in range(0, n, seg):
        fc = lo * (hi / lo) ** (k / n)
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
        lp = signal.butter(1, 6000 * bright, fs=SR, output="sos")
        ir[:, ch] = 0.5 * x + 0.5 * signal.sosfilt(lp, x)
    d = int(predelay * SR)
    ir = np.concatenate([np.zeros((d, 2)), ir])[:n]
    for dt, g in ((0.006, 0.5), (0.011, 0.35), (0.019, 0.25), (0.029, 0.18)):
        k = int(dt * SR)
        ir[k, 0] += g
        ir[int(k * 1.13), 1] += g
    return ir / np.sqrt(np.sum(ir ** 2) / 2)


def convolve_st(x, ir):
    out = np.zeros((len(x), 2))
    for ch in range(2):
        out[:, ch] = signal.fftconvolve(x[:, ch], ir[:, ch])[: len(x)]
    return out


def sfx():
    dry = buf()
    evs = plan.events()
    # 同じ種類の、ごく近い時刻の接触をまとめる
    merged = []
    for e in evs:
        if merged and e["kind"] == merged[-1]["kind"] and e["kind"] in ("clack", "floor", "table") and e["t"] - merged[-1]["t"] < 0.012:
            merged[-1]["v"] = max(merged[-1]["v"], e["v"])
            continue
        merged.append(dict(e))
    for e in merged:
        k, t = e["kind"], e["t"]
        pan = RNG.uniform(-0.2, 0.2)
        if k == "tap":
            add(dry, t, pencil_tap(1.0), 0.05, pan)
        elif k == "slide":
            add(dry, t, slide(e["dur"], e["n"]), 0.07)
        elif k == "table":
            add(dry, t, table_knock(min(1.0, (e["v"] / 1.0) ** 0.6)), 0.35, pan)
        elif k == "floor":
            crowd = 0.42 if t > SHOT["H_collapse"]["release"] else 0.6
            add(dry, t, floor_hit(min(1.0, (e["v"] / 3.0) ** 0.6)), crowd, pan)
        elif k == "clack":
            add(dry, t, block_modes(min(1.0, (e["v"] / 2.0) ** 0.6), RNG.uniform(-0.04, 0.04)), 0.2, pan)
        elif k == "place":
            j = e["j"]
            add(dry, t, table_knock(0.9) if j == 0 else block_modes(0.85, RNG.uniform(-0.025, 0.025)),
                0.3 * e["v"], RNG.uniform(-0.1, 0.1))
    # カットの切り替え
    for sid, lo, hi, g in (("E_build", 200, 2400, 0.035), ("G2_top", 300, 2000, 0.03)):
        add(dry, SHOT[sid]["start"] - 0.28, whoosh(0.5, lo, hi), g)
    # 部屋の空気感
    tone = lownoise(NS, 400, 1) * 0.0025
    dry[:, 0] += tone
    dry[:, 1] += np.roll(tone, 2000)
    wet = convolve_st(dry, reverb_ir(0.8, 2.0))
    return dry + 0.2 * wet


# ------------------------------------------------------------------ BGM
def midi(n):
    return 440.0 * 2 ** ((n - 69) / 12)


def pluck(f, dur=1.4, bright=1.0):
    n = int(dur * SR)
    t = np.arange(n) / SR
    y = np.sin(2 * np.pi * f * t) * np.exp(-t / 0.55)
    y += 0.25 * bright * np.sin(2 * np.pi * f * 3.98 * t) * np.exp(-t / 0.08)
    y += 0.12 * np.sin(2 * np.pi * f * 2.0 * t) * np.exp(-t / 0.3)
    return y * np.clip(t / 0.004, 0, 1)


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
    y = y * env * (1 + 0.06 * np.sin(2 * np.pi * 0.25 * t))
    return y / (len(notes) * 3)


def bass(f, dur):
    n = int(dur * SR)
    t = np.arange(n) / SR
    env = np.clip(t / 0.02, 0, 1) * np.clip((dur - t) / 0.3, 0, 1)
    return (np.sin(2 * np.pi * f * t) + 0.15 * np.sin(4 * np.pi * f * t)) * env


BPM = 96
BEAT = 60 / BPM
BAR = 4 * BEAT
ARP = [0, 2, 1, 3, 2, 4, 3, 1]
# D メジャー
CH = {
    "D": ([62, 66, 69, 73, 76], 50), "Bm": ([59, 62, 66, 69, 73], 47), "G": ([55, 59, 62, 66, 69], 43),
    "A": ([57, 61, 64, 66, 69], 45), "Em": ([55, 59, 62, 64, 67], 40), "F#m": ([57, 61, 64, 66, 69], 42),
    "A/C#": ([57, 61, 64, 69, 73], 49), "Gm6": ([55, 58, 62, 64, 67], 43),
}


def section(m, t0, t1, prog, level, arp=True, padg=0.10, plg=0.055, step=2, octave=12):
    t = t0
    k = 0
    while t < t1 - 0.05:
        notes, root = CH[prog[k % len(prog)]]
        d = min(BAR, t1 - t)
        add(m, t, pad([n - 12 for n in notes[:3]] + notes[1:3], d, 0.6, 1.2), padg * level)
        add(m, t, bass(midi(root - 12), d), 0.09 * level)
        if arp:
            nsteps = int(round(4 * step))
            for j in range(nsteps):
                tt = t + j * BEAT / step
                if tt >= t1 - 0.04:
                    break
                nn = notes[ARP[j % 8] % len(notes)] + octave
                add(m, tt, pluck(midi(nn), bright=0.8), plg * level * (1.0 if j % 2 == 0 else 0.72), pan=0.25 * math.sin(j))
        t += BAR
        k += 1


def music():
    m = buf()
    A, B, Ee, F, G1, G2, Hc = (SHOT[k] for k in ("A_hook", "B_one", "E_build", "F_hero", "G1_under", "G2_top", "H_collapse"))
    # 導入〜実験: 軽いアルペジオ
    section(m, 0.0, Ee["start"], ["D", "Bm", "G", "A"], 0.85)
    # 積み上げ: 細かいアルペジオ＋上昇するノイズ → ヒーローカットで解決
    section(m, Ee["start"], F["start"], ["G", "A", "Bm", "A/C#"], 1.0, step=4)
    n = int((F["start"] - Ee["start"]) * SR)
    tt = np.arange(n) / SR
    u = tt / tt[-1]
    x = RNG.standard_normal(n)
    sweep = np.zeros(n)
    for k2 in range(0, n, 1024):
        fc = 250 * (7000 / 250) ** (k2 / n) ** 1.5
        sos = signal.butter(2, [fc * 0.8, min(fc * 1.25, SR / 2 - 100)], btype="band", fs=SR, output="sos")
        sweep[k2:k2 + 1024] = signal.sosfilt(sos, x[k2:k2 + 1024])
    add(m, Ee["start"], sweep * u ** 2.5 * 0.12)
    # 解決（2個分）: 明るく
    add(m, F["start"], pluck(midi(86), 3.0), 0.06)
    section(m, F["start"], G1["start"], ["D", "A/C#", "Bm", "G"], 1.0, plg=0.06)
    # 大きな数字: ゆったり（アルペジオは半分の速さ）
    section(m, G1["start"], Hc["start"], ["G", "Em", "G", "A"], 0.9, step=1, padg=0.13, octave=24)
    # 32個目: 緊張（Bm → Gm6）→ 崩れる直前に無音
    t_cut = Hc["release"] + 0.15
    hold = pad([47, 59, 62, 66], t_cut - Hc["start"], 0.8, 0.02, 0.8)
    hold2 = pad([43, 58, 62, 64], t_cut - Hc["start"] - 1.6, 0.6, 0.02, 0.8)
    for x_, t_, g in ((hold, Hc["start"], 0.11), (hold2, Hc["start"] + 1.6, 0.07)):
        nn = int((t_cut - t_) * SR)
        x_ = x_[:nn] * np.clip((nn - np.arange(nn)) / (0.04 * SR), 0, 1)
        add(m, t_, x_, g)
    # 高い「チ…チ…」（時計のように待つ）
    for k in range(6):
        tk = Hc["lower"][0] - 0.4 + k * BEAT
        if tk < t_cut - 0.1:
            add(m, tk, pluck(midi(93), 0.5, 0.4), 0.025)
    # オチ: 下がっていく3音 → 終わりの和音
    t_o = SHOT["H_collapse"]["release"] + 2.6
    for k, nn in enumerate((81, 78, 74, 69)):
        add(m, t_o + k * BEAT * 0.5, pluck(midi(nn), 1.5), 0.07)
    t_end = t_o + 2 * BEAT
    notes, root = CH["D"]
    add(m, t_end, pad([n - 12 for n in notes[:3]] + notes, DUR - t_end, 0.5, 1.5, 1.1), 0.12)
    add(m, t_end, bass(midi(root - 12), DUR - t_end), 0.1)
    for j, nn in enumerate((74, 78, 81, 85, 88)):
        add(m, t_end + j * 0.09, pluck(midi(nn), 2.5), 0.05)
    wet = convolve_st(m, reverb_ir(2.4, 4.0, 0.03, 0.4))
    out = 0.55 * m + 0.6 * wet
    # 崩れる瞬間からオチまでは残響も切る
    i0, i1 = int(t_cut * SR), int((t_o - 0.05) * SR)
    out[i0:i1] *= np.clip(1 - (np.arange(i1 - i0) / (0.05 * SR)), 0, 1)[:, None]
    fe = int((DUR - 1.0) * SR)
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
        x = signal.sosfilt(signal.butter(2, 90, "high", fs=SR, output="sos"), x)
        add(v, item["at"], x / (np.max(np.abs(x)) + 1e-9), 0.7)
    wet = convolve_st(v, reverb_ir(0.35, 0.8, 0.005, 0.8))
    return v + 0.05 * wet


def duck_curve(v):
    e = np.abs(v).mean(axis=1)
    win = int(0.05 * SR)
    e = np.convolve(e, np.ones(win) / win, "same")
    e = np.clip(e / 0.05, 0, 1)
    out = np.zeros_like(e)
    a_up, a_dn = 1 - math.exp(-1 / (0.03 * SR)), 1 - math.exp(-1 / (0.6 * SR))
    y = 0.0
    for i in range(0, len(e), 48):
        tgt = e[i]
        y += (tgt - y) * (1 - (1 - (a_up if tgt > y else a_dn)) ** 48)
        out[i:i + 48] = y
    return 1 - 0.6 * out


def main():
    s = sfx()
    mu = music()
    v = narration()
    mu *= 0.55 * duck_curve(v)[:, None]
    mix = v + mu + 0.9 * s
    mix = np.tanh(mix * 1.1) / 1.1
    n = int(DUR * SR)
    for name, x in (("sfx", s), ("music", mu), ("narration", v), ("mix", mix)):
        sf.write(OUT / f"{name}.wav", x[:n].astype(np.float32), SR, subtype="FLOAT")
    print("peak", float(np.max(np.abs(mix))), "events", len(plan.events()))


if __name__ == "__main__":
    main()
