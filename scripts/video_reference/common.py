"""共通ユーティリティ: 外部コマンド実行、ハッシュ、原子的書き込み、マニフェスト管理。

ネットワーク通信は一切行わない。ffmpeg/ffprobe はローカル実行のみ。
"""
from __future__ import annotations

import hashlib
import json
import os
import platform
import shutil
import subprocess
import sys
import tempfile
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Any

PIPELINE_VERSION = "1.0.0"
SCHEMA_VERSION = "1.0.0"

# ステージのバージョン。処理内容を変えたら上げる（キャッシュが無効になる）
STAGE_VERSIONS = {
    "probe": "1",
    "detect": "1",
    "frames": "1",
    "audio": "1",
    "motion": "1",
    "presets": "1",
    "validate": "1",
    "report": "1",
}

REPO_ROOT = Path(__file__).resolve().parents[2]
SCHEMA_PATH = REPO_ROOT / "schemas" / "video-analysis.schema.json"


class StageError(RuntimeError):
    """ステージの失敗。メッセージはマニフェストとレポートに記録される。"""


def require_tool(name: str) -> str:
    path = shutil.which(name)
    if not path:
        raise StageError(f"{name} が見つかりません。FFmpeg をインストールして PATH に追加してください")
    return path


def run(cmd: list[str], *, text: bool = True, check: bool = True, input_bytes: bytes | None = None) -> subprocess.CompletedProcess:
    proc = subprocess.run(cmd, capture_output=True, text=text if input_bytes is None else False, input=input_bytes)
    if check and proc.returncode != 0:
        err = proc.stderr if isinstance(proc.stderr, str) else proc.stderr.decode("utf-8", "replace")
        raise StageError(f"コマンド失敗 ({Path(cmd[0]).name}, code={proc.returncode}): {tail(err)}")
    return proc


def tail(text: str, lines: int = 8) -> str:
    return "\n".join(text.strip().splitlines()[-lines:])


def sha256_file(path: Path, chunk: int = 1 << 20) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        while True:
            b = f.read(chunk)
            if not b:
                break
            h.update(b)
    return h.hexdigest()


def sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def atomic_write_bytes(path: Path, data: bytes) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=path.parent, prefix=f".{path.name}.", suffix=".tmp")
    try:
        with os.fdopen(fd, "wb") as f:
            f.write(data)
        os.replace(tmp, path)
    except BaseException:
        if os.path.exists(tmp):
            os.unlink(tmp)
        raise


def atomic_write_text(path: Path, text: str) -> None:
    atomic_write_bytes(path, text.encode("utf-8"))


def atomic_write_json(path: Path, obj: Any) -> None:
    atomic_write_text(path, json.dumps(obj, ensure_ascii=False, indent=2) + "\n")


def read_json(path: Path) -> Any:
    return json.loads(Path(path).read_text(encoding="utf-8"))


def _first_line(cmd: list[str]) -> str | None:
    try:
        out = subprocess.run(cmd, capture_output=True, text=True, timeout=20)
        return (out.stdout or out.stderr).strip().splitlines()[0]
    except Exception:
        return None


DIST_NAMES = {"PIL": "pillow", "cv2": "opencv-python-headless", "scenedetect": "scenedetect"}


def optional_module_version(name: str) -> str | None:
    import importlib.metadata as md
    import importlib.util

    if importlib.util.find_spec(name) is None:
        return None
    for dist in (DIST_NAMES.get(name, name), "opencv-python") if name == "cv2" else (DIST_NAMES.get(name, name),):
        try:
            return md.version(dist)
        except md.PackageNotFoundError:
            continue
    return "unknown"


def tool_versions() -> dict[str, str | None]:
    return {
        "pipeline": PIPELINE_VERSION,
        "python": platform.python_version(),
        "platform": platform.platform(),
        "ffmpeg": _first_line(["ffmpeg", "-hide_banner", "-version"]) if shutil.which("ffmpeg") else None,
        "ffprobe": _first_line(["ffprobe", "-hide_banner", "-version"]) if shutil.which("ffprobe") else None,
        "numpy": optional_module_version("numpy"),
        "PIL": optional_module_version("PIL"),
        "jsonschema": optional_module_version("jsonschema"),
        "cv2": optional_module_version("cv2"),
        "scenedetect": optional_module_version("scenedetect"),
    }


def now_iso() -> str:
    return time.strftime("%Y-%m-%dT%H:%M:%S%z")


def rel(path: Path, base: Path) -> str:
    """job-dir からの相対パス（区切りは常に /。OS 非依存）"""
    return Path(os.path.relpath(path, base)).as_posix()


@dataclass
class StageResult:
    status: str  # success / partial / failed / skipped
    reason: str | None = None
    data: Any = None


class Manifest:
    """job-dir/manifest.json。各ステージの状態・キャッシュキー・エラーを記録する。"""

    def __init__(self, job_dir: Path):
        self.job_dir = job_dir
        self.path = job_dir / "manifest.json"
        if self.path.exists():
            self.data = read_json(self.path)
        else:
            self.data = {"pipeline_version": PIPELINE_VERSION, "created_at": now_iso(), "stages": {}, "errors": []}

    def save(self) -> None:
        self.data["updated_at"] = now_iso()
        atomic_write_json(self.path, self.data)

    def stage(self, name: str) -> dict:
        return self.data.setdefault("stages", {}).get(name, {})

    def set_stage(self, name: str, *, status: str, cache_key: str | None, reason: str | None = None,
                  outputs: list[str] | None = None, started: float | None = None, cached: bool = False) -> None:
        entry = {
            "status": status,
            "version": STAGE_VERSIONS.get(name),
            "cache_key": cache_key,
            "reason": reason,
            "outputs": outputs or [],
            "cached": cached,
            "finished_at": now_iso(),
        }
        if started is not None:
            entry["elapsed_s"] = round(time.time() - started, 3)
        self.data.setdefault("stages", {})[name] = entry
        if status == "failed" and reason:
            self.data.setdefault("errors", []).append({"stage": name, "message": reason, "at": now_iso()})
        self.save()


def eprint(*args: Any) -> None:
    print(*args, file=sys.stderr)
