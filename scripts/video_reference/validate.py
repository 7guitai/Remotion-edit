"""analysis.json の検証: JSON Schema + タイムライン整合性 + 追加チェック。

導入キットの tools/validate_analysis.py を移植し、以下を追加:
- 参照フレーム画像の実在（base_dir 指定時）
- bbox が画面外にはみ出していないか (x+w<=1, y+h<=1)
- evidence.status=unknown なら confidence は null
- 実データ（is_example=false）は sha256 必須、rights_status は confirmed か synthetic
"""
from __future__ import annotations

import json
from pathlib import Path

from .common import SCHEMA_PATH


def _schema_errors(data) -> list[str]:
    from jsonschema import Draft202012Validator

    schema = json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))
    return [f"{list(e.absolute_path)}: {e.message}" for e in Draft202012Validator(schema).iter_errors(data)]


def _walk_evidence(data):
    for c in data["cuts"]:
        yield c["id"], c["evidence"]
        for o in c["observations"]:
            yield f"{c['id']}/{o['kind']}", o["evidence"]
    for o in data["story_beats"]:
        yield f"story/{o['kind']}", o["evidence"]
    if data.get("audio_summary"):
        yield "audio_summary", data["audio_summary"]["evidence"]


def _walk_bboxes(data):
    def obs(o, name):
        if o.get("bbox"):
            yield name, o["bbox"]
        for k in o.get("keyframes", []):
            if k.get("bbox"):
                yield f"{name}@{k['time_ms']}", k["bbox"]

    for c in data["cuts"]:
        for o in c["observations"]:
            yield from obs(o, f"{c['id']}/{o['kind']}")
    for o in data["story_beats"]:
        yield from obs(o, f"story/{o['kind']}")


def validate(data, base_dir: Path | None = None) -> list[str]:
    errors = _schema_errors(data)
    if errors:
        return errors
    duration = data["video"]["duration_ms"]
    cursor = 0
    ids: set[str] = set()

    def check_obs(o, start, end, name):
        if not start <= o["start_ms"] < o["end_ms"] <= end:
            errors.append(f"{name}: observation outside parent or empty")
        keys = [k["time_ms"] for k in o.get("keyframes", [])]
        if keys != sorted(set(keys)) or any(not o["start_ms"] <= t <= o["end_ms"] for t in keys):
            errors.append(f"{name}: invalid keyframe ordering or bounds")

    for c in data["cuts"]:
        cid = c["id"]
        if cid in ids:
            errors.append(f"{cid}: duplicate ID")
        ids.add(cid)
        if c["start_ms"] != cursor or c["end_ms"] <= c["start_ms"]:
            errors.append(f"{cid}: gap, overlap, or invalid duration")
        if any(not c["start_ms"] <= f["time_ms"] < c["end_ms"] for f in c["frames"]):
            errors.append(f"{cid}: frame outside cut")
        for o in c["observations"]:
            check_obs(o, c["start_ms"], c["end_ms"], cid)
        cursor = c["end_ms"]
    if data["cuts"] and data["cuts"][0]["boundary_type"] != "start":
        errors.append(f"{data['cuts'][0]['id']}: first cut must have boundary_type 'start'")
    if cursor != duration:
        errors.append("last cut does not end at video duration")
    for o in data["story_beats"]:
        check_obs(o, 0, duration, "story beat")
    for p in data["presets"]:
        if not set(p["source_cut_ids"]) <= ids:
            errors.append(f"{p['id']}: unknown source cut")
    preset_ids = [p["id"] for p in data["presets"]]
    if len(preset_ids) != len(set(preset_ids)):
        errors.append("duplicate preset ID")

    for name, ev in _walk_evidence(data):
        if ev["status"] == "unknown" and ev["confidence"] is not None:
            errors.append(f"{name}: status unknown must have confidence null")
    for name, b in _walk_bboxes(data):
        if b["x"] + b["w"] > 1 + 1e-6 or b["y"] + b["h"] > 1 + 1e-6:
            errors.append(f"{name}: bbox exceeds frame")

    src = data["source"]
    if not src["is_example"]:
        if src["sha256"] is None:
            errors.append("source.sha256 is required for real analysis")
        if src["rights_status"] == "unknown":
            errors.append("source.rights_status is unknown (権利確認が必要)")

    if base_dir is not None:
        paths = [f["path"] for c in data["cuts"] for f in c["frames"]]
        paths += [p for _, ev in _walk_evidence(data) for p in ev["frame_paths"]]
        for p in sorted(set(paths)):
            if Path(p).is_absolute() or ".." in Path(p).parts:
                errors.append(f"{p}: frame path must be relative to job dir")
            elif not (base_dir / p).is_file():
                errors.append(f"{p}: frame file missing")
    return errors


def main(argv=None) -> int:
    import argparse

    ap = argparse.ArgumentParser(description="analysis.json を検証する")
    ap.add_argument("analysis", type=Path)
    ap.add_argument("--check-files", action="store_true", help="フレーム画像の実在も確認（analysis.json のディレクトリ基準）")
    a = ap.parse_args(argv)
    data = json.loads(a.analysis.read_text(encoding="utf-8"))
    errs = validate(data, a.analysis.resolve().parent if a.check_files else None)
    print("\n".join(errs) if errs else "PASS: schema and timeline checks")
    return 1 if errs else 0
