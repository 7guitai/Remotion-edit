"""効果音・BGM・ナレーションを合成して audio/out/ に書き出す。

- 転がる音: シミュレーションの速さ・回転数から、板の上（ゴロゴロ）とフェルトの上（こもった音）を合成。
  中空の鉄球には殻の共鳴を足す。スローモーションのカットは音も低く引き伸ばす。
- 止めにぶつかる音・跳ねて着地する音: MuJoCo の接触と球の高さから。
- BGM: カット割りに合わせて合成（導入 → スタート前の静けさ → レース中は無音 → スロー → 解説 → 盛り上げ → 解決）。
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




# ------------------------------------------------------------------ 効果音
def shell_ring(strength, R, slow=1.0):
    """中空の鉄球の殻の響き（薄い球殻の曲げモード。塗装でかなり減衰する）"""
    f0 = 1650.0 * (0.04 / R)
    n = int(SR * 0.6 / slow)
    t = np.arange(n) / SR
    y = np.zeros(n)
    for ratio, a, tau in ((1.0, 1.0, 0.09), (1.52, 0.7, 0.07), (2.27, 0.45, 0.05), (3.1, 0.3, 0.035)):
        f = f0 * ratio * slow
        y += a * np.sin(2 * np.pi * f * t + RNG.uniform(0, 6.28)) * np.exp(-t / (tau / slow))
    return y / (np.max(np.abs(y)) + 1e-9) * strength


def stop_hit(strength, hollow, R, slow=1.0):
    """フェルトを貼った止めにぶつかる「ドスッ」＋木の台の胴鳴り（中空なら殻の響き）"""
    n = int(SR * 0.7 / slow)
    t = np.arange(n) / SR
    thump = lownoise(n, 220 * slow + 40, 2) * env_exp(n, 0.035 / slow, 0.002)
    thump /= np.max(np.abs(thump)) + 1e-9
    body = sum(a * np.sin(2 * np.pi * f * slow * t) * np.exp(-t / (d / slow)) for f, a, d in ((140, 1.0, 0.06), (233, 0.6, 0.045), (410, 0.3, 0.03)))
    body /= np.max(np.abs(body)) + 1e-9
    y = 0.9 * thump + 0.55 * body
    if hollow:
        r_ = shell_ring(1.0, R, slow)[:n]
        y[:len(r_)] += 0.32 * r_
    else:
        tick = bandnoise(n, 700 * slow + 200, 4000 * slow + 800) * env_exp(n, 0.004 / slow, 0.0003)
        y += 0.25 * tick / (np.max(np.abs(tick)) + 1e-9)
    return y / np.max(np.abs(y)) * strength


def land_knock(strength, hollow, R, slow=1.0):
    n = int(SR * 0.3 / slow)
    t = np.arange(n) / SR
    y = lownoise(n, 300 * slow + 60, 2) * env_exp(n, 0.02 / slow, 0.001)
    y /= np.max(np.abs(y)) + 1e-9
    if hollow:
        r_ = shell_ring(1.0, R, slow)[:n]
        y[:len(r_)] += 0.25 * r_
    return y / np.max(np.abs(y)) * strength


def gate_click():
    n = int(SR * 0.25)
    t = np.arange(n) / SR
    y = bandnoise(n, 1800, 9000) * env_exp(n, 0.004, 0.0002)
    y += 0.5 * np.sin(2 * np.pi * 2600 * t) * np.exp(-t / 0.02)    # アクリル板の「カン」
    y += 0.3 * np.sin(2 * np.pi * 950 * t) * np.exp(-t / 0.05)
    return y / np.max(np.abs(y))


def beep(f=2900, dur=0.09):
    n = int(SR * dur)
    t = np.arange(n) / SR
    e = np.clip(t / 0.003, 0, 1) * np.clip((dur - t) / 0.01, 0, 1)
    return np.sin(2 * np.pi * f * t) * e


def rolling(shot):
    """1つのカットの転がる音（2つの球）。速さ・板/フェルト・浮いているかでノイズの大きさと音色を変える。
    スローモーションのカットは音も低く引き伸ばす"""
    t0, t1 = shot["start"], shot["end"]
    n = int((t1 - t0) * SR)
    out = np.zeros((n, 2))
    if "release" in shot:
        slow = 1.0
    elif "sim1" in shot:
        slow = (shot["sim1"] - shot["sim0"]) / (t1 - t0)
    else:
        slow = shot["speed"]
    p = slow ** 0.6   # 音の高さの縮み（全部縮めると聞こえないので控えめに）
    race = shot["race"]
    S = plan.SIM[race]
    CR = 1000
    tc = np.arange(int((t1 - t0) * CR) + 1) / CR + t0
    for i, b in enumerate(S["balls"]):
        R = b["R"]
        hollow = b["name"] == "hollow"
        amp = np.zeros(len(tc))
        felt = np.zeros(len(tc))
        rot = np.zeros(len(tc))
        z_rest = plan.ZF + R
        for j, tv in enumerate(tc):
            rt = plan.race_time(tv)
            if rt is None or rt[1] <= 0:
                continue
            loc, q, v = plan.sim_pose(race, rt[1], i)
            air = loc[2] - (plan.surface_z(loc[0]) + R / math.cos(math.atan(0))) > 0.0015 if loc[0] > plan.XF else False
            if air:
                continue
            amp[j] = (v / 2.3) ** 1.25
            felt[j] = 1.0 if loc[0] > plan.X_FELT else 0.0
            rot[j] = v / R / (2 * math.pi)    # 1秒あたりの回転数
        ts = np.arange(n) / SR
        A = np.interp(ts, tc - t0, amp)
        Fe = np.interp(ts, tc - t0, felt)
        Rot = np.interp(ts, tc - t0, rot) * slow
        phase = 2 * np.pi * np.cumsum(Rot) / SR
        wob = 1 + 0.18 * np.sin(phase) + 0.08 * np.sin(2 * phase + 1.3)
        size = (R / 0.04) ** 0.8 * (b["m"] / 0.724) ** 0.15
        low = bandnoise(n, 50 * p + 25, 260 * p + 60, 2)
        mid = bandnoise(n, 260 * p + 60, 1400 * p + 200, 2)
        hi = bandnoise(n, 1500 * p + 300, 5000 * p + 800, 2)
        grain = np.abs(lownoise(n, 40, 1))
        grain /= np.max(grain) + 1e-9
        y = (1.0 * low + 0.55 * mid * (1 - 0.8 * Fe) + 0.12 * hi * (1 - 0.95 * Fe) * (0.5 + grain)) * A * wob
        if hollow:
            f_h = 780.0 * (0.04 / R) * p
            res = bandnoise(n, f_h * 0.9, f_h * 1.12, 2)
            y += 0.35 * res * A * (1 - 0.7 * Fe)
        y *= size * (1 - 0.55 * Fe)
        pan = -0.35 if b["name"] == "solid" else 0.35
        l, r = math.cos((pan + 1) * math.pi / 4), math.sin((pan + 1) * math.pi / 4)
        out[:, 0] += y * l * 1.414
        out[:, 1] += y * r * 1.414
    # カットの頭と終わりは短くフェード
    f = int(0.03 * SR)
    out[:f] *= np.linspace(0, 1, f)[:, None]
    out[-f:] *= np.linspace(1, 0, f)[:, None]
    return out, slow


def landings(race, i):
    """止めにぶつかったあと、跳ねて着地する時刻（シミュレーションの時刻）と速さ"""
    S = plan.SIM[race]
    b = S["balls"][i]
    nm, R = b["name"], b["R"]
    zr = plan.ZF + R
    up = False
    out = []
    for k, f in enumerate(S["frames"]):
        z = f[nm][2]
        if not up and z > zr + 0.004:
            up = True
        elif up and z < zr + 0.0008:
            up = False
            vz = (S["frames"][k - 1][nm][2] - z) * S["hz"]
            out.append((f["t"], abs(vz)))
    return out


def sfx():
    dry = buf()
    for s in E["shots"]:
        if s["kind"] != "race":
            continue
        roll, slow = rolling(s)
        add(dry, s["start"], roll, 0.28 if "release" in s else 0.12)
        race = s["race"]
        S = plan.SIM[race]
        if "release" in s:
            to_tv = lambda ts, s=s: s["release"] + ts
        elif "sim1" in s:
            to_tv = lambda ts, s=s: s["start"] + (ts - s["sim0"]) / slow
        else:
            to_tv = lambda ts, s=s: s["start"] + (ts - s["sim0"]) / slow
        for h in S["hits"]:
            t = to_tv(h["t"])
            if s["start"] <= t < s["end"]:
                i = 0 if h["ball"] == "solid" else 1
                b = S["balls"][i]
                g = 0.5 * min(1.0, (h["v"] / 2.2) ** 0.8) * (b["m"] / 0.724) ** 0.25
                add(dry, t, stop_hit(1.0, h["ball"] == "hollow", b["R"], slow ** 0.6), g, -0.3 if i == 0 else 0.3)
        for i in range(2):
            b = S["balls"][i]
            for (tl, vz) in landings(race, i):
                t = to_tv(tl)
                if s["start"] <= t < s["end"]:
                    add(dry, t, land_knock(1.0, b["name"] == "hollow", b["R"], slow ** 0.6),
                        0.25 * min(1.0, vz / 0.4) * (b["m"] / 0.724) ** 0.25, -0.3 if i == 0 else 0.3)
        if "release" in s:
            add(dry, s["release"] - 0.10, gate_click(), 0.18)
            add(dry, s["release"] - 0.12, whoosh(0.3, 800, 4000), 0.02)
    # はかりの表示「ピッ」
    add(dry, SHOT["B_scale"]["start"] + 0.35, beep(), 0.025, -0.2)
    add(dry, SHOT["B_scale"]["start"] + 0.55, beep(3100), 0.022, 0.2)
    # 断面: 金属の「キン」
    add(dry, SHOT["C_cut"]["start"] + 0.08, shell_ring(1.0, 0.04), 0.05, 0.25)
    # カットの切り替え
    for sid, lo, hi, g in (("B_scale", 300, 2600, 0.03), ("C_cut", 300, 2400, 0.03), ("E_why", 200, 1800, 0.03),
                           ("F_intro", 300, 2600, 0.035), ("G_end", 200, 1600, 0.025)):
        add(dry, SHOT[sid]["start"] - 0.28, whoosh(0.5, lo, hi), g)
    # 部屋の空気感
    tone = lownoise(NS, 400, 1) * 0.0025
    dry[:, 0] += tone
    dry[:, 1] += np.roll(tone, 2000)
    wet = convolve_st(dry, reverb_ir(0.7, 1.8))
    return dry + 0.18 * wet


# ------------------------------------------------------------------ BGM
BPM = 96
BEAT = 60 / BPM
BAR = 4 * BEAT
ARP = [0, 2, 1, 3, 2, 4, 3, 1]
CH = {
    "D": ([62, 66, 69, 73, 76], 50), "Bm": ([59, 62, 66, 69, 73], 47), "G": ([55, 59, 62, 66, 69], 43),
    "A": ([57, 61, 64, 66, 69], 45), "Em": ([55, 59, 62, 64, 67], 40), "F#m": ([57, 61, 64, 66, 69], 42),
    "A/C#": ([57, 61, 64, 69, 73], 49), "Gmaj7": ([55, 59, 62, 66, 69], 43), "Asus": ([57, 62, 64, 69, 74], 45),
}


def section(m, t0, t1, prog, level, arp=True, padg=0.10, plg=0.055, step=2, octave=12, fade_out=0.0):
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


def cut_after(x, t_cut, fade=0.05):
    i = int(t_cut * SR)
    f = int(fade * SR)
    if i < len(x):
        x[i:i + f] *= np.linspace(1, 0, min(f, len(x) - i))[:, None]
        x[i + f:] = 0


def music():
    m = buf()
    A, D, Ds, Ew, F1, F2, G = (SHOT[k] for k in ("A_hook", "D_race", "D_slow", "E_why", "F_intro", "F_race", "G_end"))
    # 導入: 軽いアルペジオ（何が起きるんだろう）
    intro = buf()
    section(intro, 0.0, D["start"], ["D", "Bm", "G", "A"], 0.85)
    cut_after(intro, D["start"] + 0.05, 0.3)
    m += intro
    # スタート前の静けさ: 低い持続音と時計のような「チ…チ…」→ スタートで無音
    hold = buf()
    add(hold, D["start"], pad([45, 57, 62, 64], D["release"] - D["start"] + 0.4, 0.5, 0.05, 0.8), 0.10)
    for k in range(4):
        tk = D["start"] + 0.1 + k * BEAT * 0.5
        if tk < D["release"] - 0.15:
            add(hold, tk, pluck(midi(93), 0.4, 0.4), 0.022)
    cut_after(hold, D["release"] - 0.06, 0.03)
    m += hold
    # スローモーション: ゆっくり広がる和音
    slow = buf()
    add(slow, Ds["start"] + 0.3, pad([47, 59, 62, 66, 71], 2.4, 1.2, 1.5, 0.6), 0.10)
    add(slow, Ds["start"] + 2.7, pad([43, 55, 59, 62, 66, 74], Ds["end"] - Ds["start"] - 2.4, 0.8, 1.5, 0.9), 0.11)
    add(slow, Ds["start"] + 2.3, pluck(midi(78), 3.0), 0.05)
    add(slow, Ds["start"] + 2.45, pluck(midi(83), 3.0), 0.045)
    m += slow
    # 解説: 落ち着いたアルペジオ
    ex = buf()
    section(ex, Ew["start"], F1["start"], ["G", "D", "A", "Bm"], 0.8, step=2, padg=0.09, plg=0.05, octave=12)
    m += ex
    # レース2の前: 細かいアルペジオで盛り上げる → スタートで無音
    bd = buf()
    section(bd, F1["start"], F2["release"] + 0.2, ["Bm", "G", "D", "Asus"], 1.0, step=4)
    nn = int((F2["release"] - F1["start"]) * SR)
    tt = np.arange(nn) / SR
    u = tt / tt[-1]
    x = RNG.standard_normal(nn)
    sweep = np.zeros(nn)
    for k2 in range(0, nn, 1024):
        fc = 250 * (6000 / 250) ** (k2 / nn) ** 1.5
        sos = signal.butter(2, [fc * 0.8, min(fc * 1.25, SR / 2 - 100)], btype="band", fs=SR, output="sos")
        sweep[k2:k2 + 1024] = signal.sosfilt(sos, x[k2:k2 + 1024])
    add(bd, F1["start"], sweep * u ** 2.5 * 0.08)
    cut_after(bd, F2["release"] - 0.06, 0.03)
    m += bd
    # 決着 → 結び: 明るい和音で解決
    t_res = F2["release"] + 2.6
    res = buf()
    for j, nn_ in enumerate((74, 78, 81, 86)):
        add(res, t_res + j * 0.08, pluck(midi(nn_), 2.5), 0.06)
    section(res, t_res, DUR - 1.2, ["D", "A/C#", "Bm", "G"], 0.9, step=2, padg=0.10, plg=0.05)
    t_end = DUR - 3.2
    notes, root = CH["D"]
    add(res, t_end, pad([n - 12 for n in notes[:3]] + notes, 3.0, 0.5, 1.5, 1.1), 0.10)
    m += res
    wet = convolve_st(m, reverb_ir(2.4, 4.0, 0.03, 0.4))
    out = 0.55 * m + 0.6 * wet
    # レース中は残響も切って、球の音だけにする
    for s in (D, F2):
        i0 = int((s["release"] - 0.06) * SR)
        i1 = int((s["release"] + 2.0) * SR)
        out[i0:i1] *= 0.0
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
    mix = v + mu + 1.0 * s
    mix = np.tanh(mix * 1.1) / 1.1
    n = int(DUR * SR)
    for name, x in (("sfx", s), ("music", mu), ("narration", v), ("mix", mix)):
        sf.write(OUT / f"{name}.wav", x[:n].astype(np.float32), SR, subtype="FLOAT")
    print("peak", float(np.max(np.abs(mix))), "sfx peak", float(np.max(np.abs(s))))


if __name__ == "__main__":
    main()
