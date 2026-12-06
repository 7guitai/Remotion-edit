"""効果音（ポップ音・スウッシュ音）を合成して public/se/ に書き出す（外部素材なし）。"""
import wave
from pathlib import Path

import numpy as np

SR = 48000
OUT = Path(__file__).resolve().parent.parent / "public" / "se"


def save(name: str, x: np.ndarray) -> None:
    x = np.clip(x / np.max(np.abs(x)) * 0.8, -1, 1)
    with wave.open(str(OUT / name), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((x * 32767).astype(np.int16).tobytes())


def pop() -> np.ndarray:
    t = np.arange(int(SR * 0.12)) / SR
    freq = 900 * np.exp(-t * 18) + 500
    phase = 2 * np.pi * np.cumsum(freq) / SR
    return np.sin(phase) * np.exp(-t * 35)


def whoosh() -> np.ndarray:
    n = int(SR * 0.35)
    t = np.arange(n) / SR
    noise = np.random.default_rng(0).standard_normal(n)
    # 簡易ローパス（移動平均の幅を時間で変える）で風切り音っぽく
    env = np.sin(np.pi * t / t[-1]) ** 2
    smooth = np.convolve(noise, np.ones(24) / 24, mode="same")
    return smooth * env


def ding() -> np.ndarray:
    t = np.arange(int(SR * 0.6)) / SR
    x = sum(np.sin(2 * np.pi * f * t) * a for f, a in [(1320, 1), (1760, 0.5), (2640, 0.25)])
    return x * np.exp(-t * 7)


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    save("pop.wav", pop())
    save("whoosh.wav", whoosh())
    save("ding.wav", ding())
    print("saved:", ", ".join(p.name for p in sorted(OUT.glob("*.wav"))))
