"""probe ステージ: ffprobe でメタデータを取得する（実測）。"""
from __future__ import annotations

import json
from fractions import Fraction
from pathlib import Path

from .common import StageError, require_tool, run


def _fraction(value: str | None) -> Fraction | None:
    if not value or value in ("0/0", "N/A"):
        return None
    try:
        f = Fraction(value)
    except (ValueError, ZeroDivisionError):
        return None
    return f if f > 0 else None


def _float(value) -> float | None:
    try:
        v = float(value)
    except (TypeError, ValueError):
        return None
    return v if v == v else None  # NaN を除外


def probe(input_path: Path) -> dict:
    require_tool("ffprobe")
    proc = run(["ffprobe", "-v", "error", "-print_format", "json", "-show_format", "-show_streams", str(input_path)], check=False)
    if proc.returncode != 0:
        raise StageError(f"ffprobe が入力を読めません（破損または非対応形式の可能性）: {proc.stderr.strip()[-400:]}")
    raw = json.loads(proc.stdout or "{}")
    streams = raw.get("streams", [])
    video = next((s for s in streams if s.get("codec_type") == "video" and not s.get("disposition", {}).get("attached_pic")), None)
    if video is None:
        raise StageError("映像ストリームがありません")
    audio = [s for s in streams if s.get("codec_type") == "audio"]

    avg = _fraction(video.get("avg_frame_rate"))
    real = _fraction(video.get("r_frame_rate"))
    fps = avg or real
    if fps is None:
        raise StageError("フレームレートを取得できません")
    fps = fps.limit_denominator(1001 * 1000)

    width, height = int(video.get("width") or 0), int(video.get("height") or 0)
    rotation = 0
    for sd in video.get("side_data_list", []) or []:
        if "rotation" in sd:
            rotation = int(_float(sd["rotation"]) or 0)
    if abs(rotation) % 180 == 90:
        width, height = height, width
    if width <= 0 or height <= 0:
        raise StageError("解像度を取得できません")

    stream_duration = _float(video.get("duration"))
    format_duration = _float(raw.get("format", {}).get("duration"))

    # r_frame_rate と avg_frame_rate が異なる場合は VFR の可能性（detect ステージで PTS 間隔から確定する）
    vfr_hint = None
    if avg and real:
        vfr_hint = abs(float(avg) - float(real)) / float(real) > 0.01

    return {
        "ffprobe": raw,
        "width": width,
        "height": height,
        "rotation": rotation,
        "fps_num": fps.numerator,
        "fps_den": fps.denominator,
        "r_frame_rate": video.get("r_frame_rate"),
        "avg_frame_rate": video.get("avg_frame_rate"),
        "time_base": video.get("time_base"),
        "video_start_time": _float(video.get("start_time")) or 0.0,
        "stream_duration_s": stream_duration,
        "format_duration_s": format_duration,
        "nb_frames": int(video["nb_frames"]) if str(video.get("nb_frames", "")).isdigit() else None,
        "vfr_hint": vfr_hint,
        "has_audio": bool(audio),
        "audio_codec": audio[0].get("codec_name") if audio else None,
        "audio_sample_rate": int(audio[0]["sample_rate"]) if audio and audio[0].get("sample_rate") else None,
        "video_codec": video.get("codec_name"),
    }
