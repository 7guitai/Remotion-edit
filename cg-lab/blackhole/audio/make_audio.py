"""深宇宙の重低音シネマティックBGM＋スケール遷移スウィッシュ(シュッ)＋数値確定チャイム＋VOICEVOX。
  python3 audio/make_audio.py → audio/out/mix.wav
"""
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
rng = np.random.default_rng(108)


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


def make_whoosh(dur=0.42):
    """スケール切り替わり時の『シュッ』という短いシネマティック・スウィッシュ。"""
    n = int(SR * dur)
    t = np.arange(n) / SR
    noise = rng.standard_normal(n)
    sos = butter(3, [420, 2600], btype="band", fs=SR, output="sos")
    s = sosfilt(sos, noise)
    env = np.sin(math.pi * t / dur) ** 1.6
    sig = s * env
    return sig / (np.max(np.abs(sig)) + 1e-9)


def make_chime(freq=1174.66, dur=0.55):
    """数値確定・マイルストーン表示時の透明な確認音。"""
    n = int(SR * dur)
    t = np.arange(n) / SR
    sig = (np.sin(2 * math.pi * freq * t) + 0.35 * np.sin(2 * math.pi * freq * 2.0 * t)) * np.exp(-t * 9.0)
    return sig / (np.max(np.abs(sig)) + 1e-9)


def make_cosmic_bed():
    t = np.arange(N) / SR
    bed = np.zeros((N, 2), dtype=np.float64)
    chords = [
        (0.0, 10.5, [73.42, 146.83, 220.00, 349.23]),   # Dm7
        (10.5, 23.5, [58.27, 116.54, 174.61, 293.66]),  # Bbmaj7
        (23.5, 39.5, [65.41, 130.81, 196.00, 329.63]),  # Cmaj7
        (39.5, 52.0, [55.00, 110.00, 164.81, 220.00, 293.66]),  # Colossal finale
    ]
    for idx_c, (t0, t1, freqs) in enumerate(chords):
        i0, i1 = int(t0 * SR), min(N, int(t1 * SR))
        tt = t[i0:i1] - t0
        dur = (i1 - i0) / SR
        env = np.clip(tt / 0.8, 0, 1) * np.clip((dur - tt) / 0.8, 0, 1)
        pad = np.zeros_like(tt)
        for idx, f in enumerate(freqs):
            pad += 0.5 * np.sin(2 * math.pi * f * tt) + 0.5 * np.sin(2 * math.pi * (f * 1.003) * tt)
            pad *= 1.0 if idx == 0 else 0.95
        gain = 0.042 + idx_c * 0.012
        bed[i0:i1, 0] += pad * env * gain
        bed[i0:i1, 1] += pad * env * gain

    # TON 618 登場に向けて深宇宙サブウーファー・スウェル
    i_sw0, i_sw1 = int(30.0 * SR), int(41.0 * SR)
    ts = t[i_sw0:i_sw1] - 30.0
    sw_env = np.sin(math.pi * ts / 11.0) ** 2
    sub = np.sin(2 * math.pi * 48.0 * ts) * sw_env * 0.09
    bed[i_sw0:i_sw1, 0] += sub
    bed[i_sw0:i_sw1, 1] += sub
    return bed


def main():
    mix = make_cosmic_bed()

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
            voice_buf[i0:i1, 0] += chunk * 0.94
            voice_buf[i0:i1, 1] += chunk * 0.94
            speech_env[i0:i1] = 1.0

    sos_env = butter(2, 3.0, btype="low", fs=SR, output="sos")
    duck = 1.0 - 0.45 * np.clip(sosfilt(sos_env, speech_env), 0.0, 1.0)
    mix *= duck[:, None]

    sfx = np.zeros((N, 2), dtype=np.float64)
    whoosh = make_whoosh()
    chime_lo = make_chime(987.77, 0.5)
    chime_hi = make_chime(1479.98, 0.65)

    # 冒頭「？」出現チャイム
    add_stereo(sfx, chime_lo, 0.45, pan=0.0, gain=0.14)

    # スケール遷移のシュッ音＆数値確定チャイム
    for t_w in (4.3, 9.0, 16.0, 23.5, 31.0, 39.5):
        add_stereo(sfx, whoosh, t_w, pan=0.0, gain=0.16)
    for t_c in (9.2, 16.2, 23.7, 31.2, 39.8):
        add_stereo(sfx, chime_hi, t_c, pan=0.15, gain=0.13)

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
