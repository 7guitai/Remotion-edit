"""audio ステージ: ラウドネス・トゥルーピーク・無音区間・カットごとの音量・音の立ち上がり候補。

- integrated LUFS / true peak: FFmpeg ebur128 (peak=true) の実測
- 無音区間: FFmpeg silencedetect の実測
- カットごとの RMS / ピーク: 16 kHz モノラルに変換した PCM から計算（実測。ただしダウンミックス後）
- 立ち上がり候補: 20 ms 窓のエネルギー急増。BGM/効果音/発話の区別はしない（推定・候補）
混合音声から BGM・効果音を分離したとは主張しない。音声なしならスキップ。
"""
from __future__ import annotations

import re
import subprocess
from pathlib import Path

import numpy as np

from .common import StageError, require_tool, run

SR = 16000


def loudness(input_path: Path, silence_db: float, silence_min_s: float) -> dict:
    require_tool("ffmpeg")
    proc = run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(input_path), "-map", "0:a:0", "-af",
                f"ebur128=peak=true,silencedetect=n={silence_db}dB:d={silence_min_s}", "-f", "null", "-"], check=False)
    if proc.returncode != 0:
        raise StageError("音声の解析に失敗しました: " + proc.stderr.strip()[-300:])
    err = proc.stderr
    summary = err[err.rfind("Summary:"):] if "Summary:" in err else ""
    m_i = re.search(r"I:\s+(-?[0-9.]+|-inf)\s+LUFS", summary)
    m_tp = re.search(r"True peak:\s+Peak:\s+(-?[0-9.]+|-inf)\s+dBFS", summary)

    def _num(m):
        if not m or "inf" in m.group(1):
            return None
        return float(m.group(1))

    silences = []
    start = None
    for line in err.splitlines():
        m = re.search(r"silence_start:\s*(-?[0-9.]+)", line)
        if m:
            start = max(0.0, float(m.group(1)))
        m = re.search(r"silence_end:\s*(-?[0-9.]+)", line)
        if m and start is not None:
            silences.append([int(round(start * 1000)), int(round(float(m.group(1)) * 1000))])
            start = None
    return {"integrated_lufs": _num(m_i), "true_peak_dbtp": _num(m_tp), "silences_ms": silences,
            "open_silence_start_ms": int(round(start * 1000)) if start is not None else None}


def pcm(input_path: Path) -> np.ndarray:
    proc = subprocess.run(["ffmpeg", "-hide_banner", "-v", "error", "-i", str(input_path), "-map", "0:a:0", "-ac", "1",
                           "-ar", str(SR), "-f", "f32le", "pipe:1"], capture_output=True)
    if proc.returncode != 0:
        raise StageError("音声の PCM 変換に失敗しました")
    return np.frombuffer(proc.stdout, dtype=np.float32)


def db(x: float) -> float | None:
    return None if x <= 1e-9 else round(20 * np.log10(x), 2)


def onsets(x: np.ndarray, win_s: float = 0.02, rise_db: float = 12.0, floor_db: float = -45.0) -> list[int]:
    win = max(1, int(SR * win_s))
    n = len(x) // win
    if n < 3:
        return []
    rms = np.sqrt(np.mean(x[: n * win].reshape(n, win) ** 2, axis=1) + 1e-12)
    lv = 20 * np.log10(rms)
    out = []
    for i in range(2, n):
        base = max(lv[i - 2], lv[i - 1])
        if lv[i] > floor_db and lv[i] - base >= rise_db:
            t = int(i * win * 1000 / SR)
            if not out or t - out[-1] > 150:
                out.append(t)
    return out


def audio_stage(input_path: Path, cuts: list[dict], settings: dict) -> dict:
    s = {"silence_db": -50.0, "silence_min_s": 0.3, **settings}
    lo = loudness(input_path, s["silence_db"], s["silence_min_s"])
    x = pcm(input_path)
    per_cut = []
    for c in cuts:
        a, b = int(c["start_ms"] * SR / 1000), int(c["end_ms"] * SR / 1000)
        seg = x[a:b]
        if seg.size == 0:
            per_cut.append({"id": c["id"], "rms_dbfs": None, "peak_dbfs": None})
            continue
        per_cut.append({"id": c["id"], "rms_dbfs": db(float(np.sqrt(np.mean(seg ** 2)))), "peak_dbfs": db(float(np.max(np.abs(seg))))})
    return {"settings": s, **lo, "per_cut": per_cut, "onsets_ms": onsets(x), "pcm_duration_ms": int(len(x) * 1000 / SR)}
