#!/usr/bin/env python3
"""Synthesised SFX for hashira: 48 kHz mono, peak -6 dBFS."""
import wave
from pathlib import Path
import numpy as np

SR = 48000
OUT = Path(__file__).resolve().parent / "assets"
rng = np.random.default_rng(7)
T = lambda d: np.arange(int(d * SR)) / SR

def filt(x, lo=0, hi=SR / 2, order=4):
    """zero-phase Butterworth-shaped band filter (circular, so loops stay seamless)"""
    f = np.fft.rfftfreq(len(x), 1 / SR)
    H = 1 / np.sqrt(1 + (f / hi) ** (2 * order))
    if lo:
        H *= 1 / np.sqrt(1 + (lo / np.maximum(f, 1e-3)) ** (2 * order))
    return np.fft.irfft(np.fft.rfft(x) * H, len(x))

def noise(d, lo=0, hi=SR / 2, order=4):
    n = int(d * SR)
    y = filt(rng.standard_normal(n), lo, hi, order)
    return y / np.std(y)

def save(name, x, fade=0.004):
    x = x - x.mean()
    if fade:
        f = int(fade * SR)
        x[:f] *= np.linspace(0, 1, f); x[-f:] *= np.linspace(1, 0, f)
    x = x / np.abs(x).max() * 10 ** (-6 / 20)
    with wave.open(str(OUT / name), "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes(np.round(x * 32767).astype(np.int16).tobytes())

def pencil(d):
    t = T(d); u = t / d
    speed = np.sin(np.pi * np.clip(u, 0, 1) ** 0.75) ** 0.6 * (1 - 0.25 * u)     # accelerate, ease off
    grain = filt(rng.standard_normal(len(t)), 0, 90, 2); grain /= np.std(grain)    # wood grain flutter
    am = np.clip(0.85 + 0.45 * grain, 0.1, 2.2)
    x = noise(d, 1200, 5200, 3) * am + 0.45 * noise(d, 280, 900, 3) * am           # graphite + wood body
    x = filt(x * speed, 180, 6500, 3)
    for k in (0.004,):                                                             # tiny tip contact
        tt = np.maximum(t - k, 0)
        x += 1.2 * np.sin(2 * np.pi * 950 * tt) * np.exp(-tt / 0.006) * (t >= k)
    return x

def step():
    d = 0.35; t = T(d)
    thud = np.sin(2 * np.pi * 82 * t) * np.exp(-t / 0.05) + 0.6 * np.sin(2 * np.pi * 146 * t) * np.exp(-t / 0.035)
    skin = noise(d, 90, 700) * np.exp(-t / 0.028) * 0.28
    return filt((thud + skin) * np.minimum(t / 0.006, 1), 0, 1800, 3)

def creak():
    d = 0.3; n = int(d * SR); imp = np.zeros(n); p = 0.015
    while p < d - 0.04:
        u = p / d
        imp[int(p * SR)] = np.sin(np.pi * u) ** 0.8 * rng.uniform(0.7, 1.0)
        p += 1 / (55 + 90 * u) * rng.uniform(0.9, 1.1)                             # stick-slip
    t = T(0.04)
    ir = sum(a * np.sin(2 * np.pi * f * t) * np.exp(-t / tau)
             for f, a, tau in ((430, 1, .008), (760, .7, .006), (1280, .35, .004)))
    return filt(np.convolve(imp, ir)[:n], 150, 3500)

def whoosh():
    d = 0.7; u = T(d) / d
    env = np.sin(np.pi * u) ** 2
    bands = [noise(d, 120, 450, 2), noise(d, 300, 1100, 2), noise(d, 700, 2200, 2)]
    w = np.sin(np.pi * u)
    x = bands[0] * (1 - 0.5 * w) + bands[1] * w * 0.6 + bands[2] * w ** 3 * 0.25
    return x * env

def tick():
    d = 0.12; t = T(d)
    x = (np.sin(2 * np.pi * 1150 * t) * np.exp(-t / 0.006) + 0.7 * np.sin(2 * np.pi * 520 * t) * np.exp(-t / 0.014)
         + 0.2 * noise(d, 800, 3500) * np.exp(-t / 0.002))
    return filt(x * np.minimum(t / 0.001, 1), 150, 4500)

def cicada():
    d = 4.0; t = T(d); x = 0
    # three distant insects; every modulator completes whole cycles in 4 s so the loop is seamless
    for lo, hi, pulse, swell, ph, a in ((3600, 4600, 118, 1, 0.0, 1.0), (4300, 5400, 147, 2, 2.1, 0.6),
                                        (2900, 3500, 92, 1, 3.7, 0.45)):
        trem = (0.5 + 0.5 * np.sin(2 * np.pi * pulse * t)) ** 2
        sw = 0.6 + 0.4 * np.sin(2 * np.pi * swell * t / d + ph)
        x = x + a * noise(d, lo, hi, 8) * (0.25 + trem) * sw
    x = x + 0.12 * noise(d, 200, 1500, 2)                                          # warm air
    return filt(x, 150, 5800, 4)

def wind():
    d = 4.0; t = T(d)
    l1 = 0.5 + 0.5 * np.sin(2 * np.pi * t / d - 1.2)
    l2 = 0.5 + 0.5 * np.sin(2 * np.pi * 2 * t / d + 0.7)
    x = noise(d, 80, 320, 2) * (0.7 + 0.3 * l2) + noise(d, 250, 700, 3) * (0.2 + 0.7 * l1) \
        + noise(d, 600, 1300, 4) * 0.22 * l1 ** 2 * (0.5 + 0.5 * l2)
    return filt(x, 60, 2400, 3)

for name, x in (("se_pencil.wav", pencil(0.55)), ("se_pencil2.wav", pencil(0.35)), ("se_step.wav", step()),
                ("se_creak.wav", creak()), ("se_whoosh.wav", whoosh()), ("se_tick.wav", tick())):
    save(name, x)
save("se_cicada.wav", cicada(), fade=0)
save("se_wind.wav", wind(), fade=0)
