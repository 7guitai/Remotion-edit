"""音をすべて合成する:
  - 真鍮スタートゲートの解除音（カチッ・カチャン）
  - 鋼球が金属レールを転がる音（速度に比例した音量・ピッチ）
  - 真鍮ゴールベルの音（銅が先、青が後、等時性テストでは完璧な同時和音！）
  - 落ち着いたシネマティックミニマルBGM（ナレーション中は自動ダッキング）
  - VOICEVOX ナレーション

  python3 audio/make_audio.py → audio/out/mix.wav
"""
import json
import math
import sys
from pathlib import Path

import numpy as np
import soundfile as sf
from scipy.signal import butter, sosfilt

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import plan  # noqa: E402

SR = 48000
DUR = plan.EDIT["duration"]
N = int(round(DUR * SR))
rng = np.random.default_rng(77)


def add_stereo(buf, sig, t_sec, pan=0.0, gain=1.0):
    i0 = int(round(t_sec * SR))
    if i0 >= N:
        return
    i1 = min(N, i0 + len(sig))
    if i1 <= 0:
        return
    s0 = max(0, -i0)
    i0 = max(0, i0)
    chunk = sig[s0:s0 + (i1 - i0)] * gain
    gl = math.sqrt(0.5 * (1.0 - pan))
    gr = math.sqrt(0.5 * (1.0 + pan))
    buf[i0:i1, 0] += chunk * gl
    buf[i0:i1, 1] += chunk * gr


def make_gate_clack():
    n = int(SR * 0.14)
    t = np.arange(n) / SR
    click = rng.standard_normal(n) * np.exp(-t * 140.0)
    sos = butter(3, [800, 3600], btype="band", fs=SR, output="sos")
    cl = sosfilt(sos, click)
    ring = (np.sin(2 * math.pi * 620 * t) + 0.5 * np.sin(2 * math.pi * 1480 * t)) * np.exp(-t * 38.0) * 0.35
    sig = cl + ring
    return sig / (np.max(np.abs(sig)) + 1e-9)


def make_bell(freq=1318.5, dur=1.4):
    """澄んだ真鍮ベルの響き。"""
    n = int(SR * dur)
    t = np.arange(n) / SR
    partials = [(1.0, 1.0, 3.2), (2.756, 0.42, 5.8), (5.404, 0.18, 10.5), (0.5, 0.25, 2.6)]
    sig = np.zeros(n)
    for mult, amp, dec in partials:
        sig += amp * np.sin(2 * math.pi * freq * mult * t) * np.exp(-t * dec)
    strike = rng.standard_normal(n) * np.exp(-t * 280.0) * 0.28
    sig += strike
    return sig / (np.max(np.abs(sig)) + 1e-9)


def make_ambient_bed():
    t = np.arange(N) / SR
    bed = np.zeros((N, 2), dtype=np.float64)
    chords = [
        (0.0, 13.0, [261.63, 329.63, 392.00, 493.88]),   # Cmaj7
        (13.0, 26.3, [220.00, 329.63, 392.00, 493.88]),  # Am9
        (26.3, 39.6, [174.61, 261.63, 329.63, 392.00]),  # Fmaj9
        (39.6, 54.0, [196.00, 293.66, 392.00, 493.88]),  # Gadd9
    ]
    for t0, t1, freqs in chords:
        i0, i1 = int(t0 * SR), min(N, int(t1 * SR))
        tt = t[i0:i1] - t0
        dur = (i1 - i0) / SR
        env = np.clip(tt / 0.5, 0, 1) * np.clip((dur - tt) / 0.6, 0, 1)
        pad = np.zeros_like(tt)
        for idx, f in enumerate(freqs):
            pad += np.sin(2 * math.pi * f * tt) * (0.28 / (idx * 0.35 + 1.0))
        bed[i0:i1, 0] += pad * env * 0.052
        bed[i0:i1, 1] += pad * env * 0.052
    return bed


def main():
    sim = json.loads((ROOT / "data" / "sim.json").read_text(encoding="utf-8"))
    mix = make_ambient_bed()

    # ナレーション
    voice_buf = np.zeros((N, 2), dtype=np.float64)
    speech_env = np.zeros(N, dtype=np.float64)
    for item in plan.EDIT["narration"]:
        wav_path = ROOT / "audio" / "voice" / f"{item['id']}.wav"
        data, _ = sf.read(str(wav_path))
        if data.ndim == 2:
            data = data.mean(axis=1)
        i0 = int(round(item["at"] * SR))
        i1 = min(N, i0 + len(data))
        if i1 > i0:
            chunk = data[:i1 - i0]
            voice_buf[i0:i1, 0] += chunk * 0.92
            voice_buf[i0:i1, 1] += chunk * 0.92
            speech_env[i0:i1] = 1.0

    sos_env = butter(2, 3.0, btype="low", fs=SR, output="sos")
    duck = 1.0 - 0.52 * np.clip(sosfilt(sos_env, speech_env), 0.0, 1.0)
    mix *= duck[:, None]

    sfx = np.zeros((N, 2), dtype=np.float64)

    # ゲート解除音
    clack = make_gate_clack()
    for ev in sim["gate_events"]:
        if ev["run"] != "finale":
            add_stereo(sfx, clack, ev["t"], pan=-0.25, gain=0.32)

    # ゴールベル（銅: 明るいE6 / 青: 落ち着いたC6 / 等時性同時着: E6+G6+B6 の輝く和音！）
    bell_copper = make_bell(1318.5, 1.5)
    bell_blue = make_bell(1046.5, 1.3)
    bell_gold = make_bell(1567.98, 1.6)
    for ev in sim["bell_events"]:
        if ev["kind"] == "copper":
            add_stereo(sfx, bell_copper, ev["t"], pan=0.22, gain=0.38)
        elif ev["kind"] == "blue":
            add_stereo(sfx, bell_blue, ev["t"], pan=-0.22, gain=0.28)
        elif ev["kind"] == "gold_sync":
            add_stereo(sfx, bell_copper, ev["t"], pan=-0.12, gain=0.34)
            add_stereo(sfx, bell_gold, ev["t"], pan=0.18, gain=0.34)

    # 転がり音（各フレームの球速に応じた繊細な金属レール走行音）
    raw_noise = rng.standard_normal(N)
    sos_roll = butter(3, [320, 1650], btype="band", fs=SR, output="sos")
    roll_tex = sosfilt(sos_roll, raw_noise)
    roll_tex /= (np.max(np.abs(roll_tex)) + 1e-9)
    vel_env = np.zeros(N, dtype=np.float64)
    fps = sim["fps"]
    for idx, fr in enumerate(sim["frames"]):
        v = max(fr["blue"]["v"], fr["copper"]["v"], fr["gold"]["v"] if fr["show_gold"] else 0.0)
        i0 = int(idx * SR / fps)
        i1 = min(N, int((idx + 1) * SR / fps))
        vel_env[i0:i1] = min(1.0, v / 2.8)
    vel_env = sosfilt(butter(2, 6.0, btype="low", fs=SR, output="sos"), vel_env)
    sfx[:, 0] += roll_tex * vel_env * 0.08
    sfx[:, 1] += roll_tex * vel_env * 0.08

    out_buf = mix + sfx + voice_buf
    peak = np.max(np.abs(out_buf))
    if peak > 0.92:
        out_buf = out_buf * (0.92 / peak)

    out_dir = ROOT / "audio" / "out"
    out_dir.mkdir(parents=True, exist_ok=True)
    sf.write(str(out_dir / "mix.wav"), out_buf, SR, subtype="PCM_16")
    print("audio OK:", out_dir / "mix.wav", f"dur={DUR}s peak={peak:.3f}")


if __name__ == "__main__":
    main()
