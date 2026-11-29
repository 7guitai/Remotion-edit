"""analyze: probe → detect → frames → audio → motion → assemble → validate → report。

再実行時は、入力 SHA-256・設定・ツールバージョン・ステージバージョン・上流キーから作るキャッシュキーが一致する
ステージを再利用する。各ステージの状態（success/partial/failed/skipped）と理由を manifest.json に記録する。
失敗しても部分結果は残し、終了コードで失敗を明示する。
"""
from __future__ import annotations

import json
import time
from pathlib import Path

from . import audio as audio_mod
from . import detect as detect_mod
from . import frames as frames_mod
from . import motion as motion_mod
from .assemble import build_analysis
from .common import (STAGE_VERSIONS, Manifest, StageError, atomic_write_json, atomic_write_text, eprint, read_json,
                     sha256_file, sha256_text, tool_versions)
from .probe import probe
from .report import render_report
from .validate import validate


class Pipeline:
    def __init__(self, input_path: Path, job_dir: Path, *, settings: dict, force: bool = False):
        self.input = input_path
        self.job = job_dir
        self.settings = settings
        self.force = force
        self.job.mkdir(parents=True, exist_ok=True)
        (self.job / "stages").mkdir(exist_ok=True)
        (self.job / "logs").mkdir(exist_ok=True)
        self.manifest = Manifest(self.job)
        self.versions = tool_versions()
        self.keys: dict[str, str] = {}
        self.failed = False

    def key(self, name: str, settings, upstream: list[str]) -> str:
        payload = {
            "input": self.input_sha,
            "stage": name,
            "stage_version": STAGE_VERSIONS[name],
            "settings": settings,
            "tools": {k: self.versions.get(k) for k in ("ffmpeg", "numpy", "cv2", "scenedetect", "PIL")},
            "upstream": [self.keys.get(u) for u in upstream],
        }
        return sha256_text(json.dumps(payload, sort_keys=True, ensure_ascii=False))

    def stage(self, name: str, settings, upstream: list[str], fn):
        """キャッシュ付きでステージを実行。戻り値は (status, data)。"""
        key = self.key(name, settings, upstream)
        self.keys[name] = key
        path = self.job / "stages" / f"{name}.json"
        if not self.force and path.exists():
            try:
                cached = read_json(path)
                outputs_ok = all((self.job / o).exists() for o in cached.get("outputs", []))
                if cached.get("cache_key") == key and outputs_ok and cached.get("status") in ("success", "partial", "skipped"):
                    self.manifest.set_stage(name, status=cached["status"], cache_key=key, reason=cached.get("reason"),
                                            outputs=cached.get("outputs", []), cached=True)
                    eprint(f"[{name}] cached ({cached['status']})")
                    return cached["status"], cached.get("data")
            except (json.JSONDecodeError, OSError):
                pass
        t0 = time.time()
        eprint(f"[{name}] running…")
        try:
            status, reason, data, outputs = fn()
        except StageError as exc:
            self.failed = True
            self.manifest.set_stage(name, status="failed", cache_key=key, reason=str(exc), started=t0)
            atomic_write_text(self.job / "logs" / f"{name}.log", str(exc) + "\n")
            eprint(f"[{name}] FAILED: {exc}")
            return "failed", None
        atomic_write_json(path, {"cache_key": key, "status": status, "reason": reason, "outputs": outputs, "data": data})
        self.manifest.set_stage(name, status=status, cache_key=key, reason=reason, outputs=outputs, started=t0)
        eprint(f"[{name}] {status}" + (f" — {reason}" if reason else ""))
        return status, data

    def run(self, *, source_meta: dict, overrides: dict | None) -> int:
        if not self.input.is_file():
            raise StageError(f"入力ファイルがありません: {self.input}")
        self.input_sha = sha256_file(self.input)
        m = self.manifest.data
        m["input"] = {"file_name": self.input.name, "sha256": self.input_sha, "size_bytes": self.input.stat().st_size}
        m["source"] = source_meta
        m["settings"] = self.settings
        m["versions"] = self.versions
        m["errors"] = []
        self.manifest.save()
        S = self.settings

        st, probe_info = self.stage("probe", {}, [], lambda: ("success", None, probe(self.input), []))
        if st == "failed":
            return self.finish(None)

        def _detect():
            d = detect_mod.detect_stage(self.input, S["detect"], overrides, probe_info)
            return "success", None, d, []

        st, det = self.stage("detect", {"detect": S["detect"], "overrides": overrides}, ["probe"], _detect)
        if st == "failed":
            return self.finish(None)

        def _frames():
            f = frames_mod.frames_stage(self.input, self.job, det, dense=S["frames"]["dense"], width=S["frames"]["width"])
            sheets = frames_mod.contact_sheets(self.job, f)
            f["contact_sheets"] = sheets
            outs = sheets + [it["path"] for c in f["cuts"] for it in c["frames"]]
            return "success", None, f, outs

        st_f, fr = self.stage("frames", S["frames"], ["detect"], _frames)

        def _audio():
            if not probe_info["has_audio"]:
                return "skipped", "音声ストリームなし", None, []
            return "success", None, audio_mod.audio_stage(self.input, det["cuts"], S["audio"]), []

        st_a, au = self.stage("audio", S["audio"], ["detect"], _audio)

        def _motion():
            if not S["motion"].get("enabled", True):
                return "skipped", "--no-motion 指定", None, []
            mo = motion_mod.motion_stage(self.input, det, probe_info, S["motion"])
            reason = None if mo["cv2"] else "OpenCV 未導入: 平行移動のみ推定"
            return ("success" if mo["cv2"] else "partial"), reason, mo, []

        st_m, mo = self.stage("motion", S["motion"], ["detect"], _motion)

        analysis = build_analysis(source=source_meta | {"sha256": self.input_sha}, probe_info=probe_info, detect=det,
                                  frames=fr if st_f != "failed" else None, audio=au if st_a == "success" else None,
                                  audio_status=st_a, motion=mo if st_m in ("success", "partial") else None)
        for name, st in (("frames", st_f), ("audio", st_a), ("motion", st_m)):
            if st == "failed":
                analysis["limitations"].append(f"{name} ステージが失敗したため該当データなし（manifest.json 参照）")
        atomic_write_json(self.job / "analysis.json", analysis)
        self.manifest.set_stage("presets", status="success", cache_key=None, outputs=["analysis.json"],
                                reason=f"{len(analysis['presets'])} presets")

        errs = validate(analysis, self.job)
        self.manifest.set_stage("validate", status="success" if not errs else "failed", cache_key=None,
                                reason=None if not errs else "; ".join(errs[:10]))
        if errs:
            self.failed = True
        return self.finish(analysis, det, au, mo, errs)

    def finish(self, analysis, det=None, au=None, mo=None, errs=None) -> int:
        report = render_report(self.manifest.data, analysis, det, au, mo, errs)
        atomic_write_text(self.job / "report.md", report)
        self.manifest.set_stage("report", status="success", cache_key=None, outputs=["report.md"])
        self.manifest.data["result"] = "failed" if self.failed or analysis is None else "success"
        self.manifest.save()
        return 1 if self.failed or analysis is None else 0
