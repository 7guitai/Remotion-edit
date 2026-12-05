"""音をすべて合成する:
  - 青い大輪の目盛り通過音（一定の澄んだカチッという刻み）
  - 銅色の小輪の目盛り通過音（少し低い金属音）
  - 銅色の小輪がレール上を滑る摩擦音（E_sound で特に明瞭に聴かせる）
  - 落ち着いたミニマルBGM（ナレーション中は自動でダッキング）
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
rng = np.random.default_rng(42)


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


def make_tick(freq=1850.0, dur=0.045, metallic=0.35):
    n = int(SR * dur)
    t = np.arange(n) / SR
    env = np.exp(-t * 95.0)
    click = np.exp(-t * 320.0) * rng.standard_normal(n) * 0.35
    tone = np.sin(2 * math.pi * freq * t) * 0.65 + np.sin(2 * math.pi * freq * 2.41 * t) * metallic
    sig = (tone * env + click)
    return sig / (np.max(np.abs(sig)) + 1e-9)


def make_slip_noise(dur_sec):
    n = int(SR * dur_sec)
    if n <= 0:
        return np.zeros(0)
    t = np.arange(n) / SR
    noise = rng.standard_normal(n)
    # 金属/木レール上を擦れる帯域（1.6kHz〜4.2kHz）＋わずかな低域擦過感
    sos_hi = butter(4, [1600, 4200], btype="band", fs=SR, output="sos")
    sos_mid = butter(3, [650, 1250], btype="band", fs=SR, output="sos")
    s = sosfilt(sos_hi, noise) * 0.75 + sosfilt(sos_mid, noise) * 0.35
    # わずかに質感のうねりを入れる
    mod = 0.78 + 0.22 * np.sin(2 * math.pi * 6.5 * t)
    fade = np.minimum(1.0, np.minimum(t / 0.18, (dur_sec - t) / 0.18))
    fade = np.clip(fade, 0.0, 1.0)
    sig = s * mod * fade
    return sig / (np.max(np.abs(sig)) + 1e-9)


def make_ambient_bed():
    """@nazenotane 風の落ち着いたミニマル・クロックワーク調の薄い和音ベッド。"""
    t = np.arange(N) / SR
    bed = np.zeros((N, 2), dtype=np.float64)
    # D major9 / Aadd9 の柔らかいマルimba/フェルトピアノ風パルス（0.45s間隔）
    chords = [
        (0.0, 21.2, [293.66, 369.99, 440.00, 554.37]),   # Dmaj7
        (21.2, 34.4, [246.94, 369.99, 440.00, 587.33]),  # Bm7
        (34.4, 41.6, [220.00, 329.63, 440.00, 554.37]),  # A
        (41.6, 52.5, [293.66, 440.00, 587.33, 739.99]),  # D
    ]
    for t0, t1, freqs in chords:
        i0, i1 = int(t0 * SR), min(N, int(t1 * SR))
        tt = t[i0:i1] - t0
        dur = (i1 - i0) / SR
        env = np.clip(tt / 0.4, 0, 1) * np.clip((dur - tt) / 0.5, 0, 1)
        pad = np.zeros_like(tt)
        for idx, f in enumerate(freqs):
            pad += np.sin(2 * math.pi * f * tt) * (0.28 / (idx * 0.35 + 1.0))
        bed[i0:i1, 0] += pad * env * 0.055
        bed[i0:i1, 1] += pad * env * 0.055
    return bed


def main():
    sim = json.loads((ROOT / "data" / "sim.json").read_text(encoding="utf-8"))
    mix = make_ambient_bed()

    # ナレーション読み込み＋ダッキングマスク作成
    voice_buf = np.zeros((N, 2), dtype=np.float64)
    speech_env = np.zeros(N, dtype=np.float64)
    for item in plan.EDIT["narration"]:
        wav_path = ROOT / "audio" / "voice" / f"{item['id']}.wav"
        data, sr = sf.read(str(wav_path))
        if data.ndim == 2:
            data = data.mean(axis=1)
        i0 = int(round(item["at"] * SR))
        i1 = min(N, i0 + len(data))
        if i1 > i0:
            chunk = data[:i1 - i0]
            voice_buf[i0:i1, 0] += chunk * 0.92
            voice_buf[i0:i1, 1] += chunk * 0.92
            speech_env[i0:i1] = 1.0

    # ナレーション中はBGMを少し下げる
    sos_env = butter(2, 3.0, btype="low", fs=SR, output="sos")
    duck = 1.0 - 0.52 * np.clip(sosfilt(sos_env, speech_env), 0.0, 1.0)
    mix *= duck[:, None]

    # 目盛り通過音（青: 左寄り高音クリア / 銅: 右寄り中音ウォーム）
    sfx = np.zeros((N, 2), dtype=np.float64)
    tick_blue = make_tick(1960.0, dur=0.042, metallic=0.25)
    tick_copper = make_tick(1120.0, dur=0.052, metallic=0.45)

    for ev in sim["tick_events"]:
        t = ev["t"]
        shot = ev["shot"]
        if ev["kind"] == "blue":
            g = 0.28 if shot == "E_sound" else 0.14
            add_stereo(sfx, tick_blue, t, pan=-0.28, gain=g)
        else:
            g = 0.20 if shot == "E_sound" else 0.12
            add_stereo(sfx, tick_copper, t, pan=0.28, gain=g)

    # 銅輪の滑り摩擦音
    for seg in sim["slip_segments"]:
        dur = seg["t1"] - seg["t0"]
        sl = make_slip_noise(dur)
        g = seg["gain"] * (0.14 if seg["shot"] == "E_sound" else 0.075)
        add_stereo(sfx, sl, seg["t0"], pan=0.22, gain=g)

    # E_sound の最後は余韻の和音
    t_end = 48.2
    n_ch = int(SR * 1.5)
    tc = np.arange(n_ch) / SR
    ch = (np.sin(2 * math.pi * 587.33 * tc) + 0.6 * np.sin(2 * math.pi * 880.0 * tc)) * np.exp(-tc * 2.8)
    add_stereo(sfx, ch, t_end, pan=0.0, gain=0.10)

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
