"""参考動画の演出分析 CLI。

    python3 -m scripts.video_reference analyze --input ref.mp4 --out artifacts/video-reference/job1 --rights-confirmed
    python3 -m scripts.video_reference validate artifacts/video-reference/job1/analysis.json --check-files
    python3 -m scripts.video_reference synth --preset basic --out artifacts/video-reference/synth/basic.mp4
    python3 -m scripts.video_reference plan --analysis .../analysis.json --script script.json --out plan.json
    python3 -m scripts.video_reference review --video out/demo.mp4 --plan plan.json --out .../review
    python3 -m scripts.video_reference doctor
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from .common import StageError, eprint, read_json, tool_versions


def cmd_analyze(a) -> int:
    if not (a.rights_confirmed or a.synthetic):
        eprint("エラー: 権利確認が記録されていません。権利を確認済みの動画なら --rights-confirmed、"
               "自作の合成動画なら --synthetic を付けてください（権利フラグは本人確認の記録であって法的判断ではありません）。")
        return 2
    from .pipeline import Pipeline

    settings = {
        "detect": {"detector": a.detector, "adaptive_threshold": a.threshold, "min_content": a.min_content,
                   "min_cut_frames": a.min_cut_frames},
        "frames": {"dense": a.dense, "width": a.frame_width},
        "audio": {"silence_db": a.silence_db, "silence_min_s": a.silence_min},
        "motion": {"enabled": not a.no_motion},
    }
    overrides = read_json(a.overrides) if a.overrides else None
    source = {
        "id": a.source_id or a.input.stem,
        "url": a.source_url,
        "rights_status": "synthetic" if a.synthetic else "confirmed",
        "is_example": False,
    }
    try:
        code = Pipeline(a.input, a.out, settings=settings, force=a.force).run(source_meta=source, overrides=overrides)
    except StageError as exc:
        eprint(f"失敗: {exc}")
        return 1
    print(f"{'PASS' if code == 0 else 'FAILED'}: {a.out / 'analysis.json'}  report: {a.out / 'report.md'}")
    return code


def cmd_validate(a) -> int:
    from .validate import main

    return main([str(a.analysis)] + (["--check-files"] if a.check_files else []))


def cmd_synth(a) -> int:
    from .synth import synth

    truth = synth(a.preset, a.out)
    print(json.dumps(truth, ensure_ascii=False))
    return 0


def cmd_plan(a) -> int:
    from .plan import make_plan

    plan = make_plan(read_json(a.analysis), read_json(a.script), fps=a.fps)
    from .common import atomic_write_json

    atomic_write_json(a.out, plan)
    print(f"plan: {a.out}  cuts={len(plan['cuts'])} total_frames={plan['total_frames']} @ {plan['fps']}fps")
    return 0


def cmd_review(a) -> int:
    from .review import review

    result = review(a.video, read_json(a.plan), a.out, reference_job=a.reference)
    print(f"{result['verdict']}: {a.out / 'quality-report.md'}")
    return 0 if result["gates_passed"] else 1


def cmd_doctor(_a) -> int:
    v = tool_versions()
    req = {"ffmpeg": v["ffmpeg"], "ffprobe": v["ffprobe"], "numpy": v["numpy"], "PIL": v["PIL"], "jsonschema": v["jsonschema"]}
    opt = {"cv2 (動き: 倍率/回転)": v["cv2"], "scenedetect (--detector pyscenedetect)": v["scenedetect"]}
    ok = True
    print("必須:")
    for k, val in req.items():
        print(f"  {'OK ' if val else 'NG '} {k}: {val or '未導入'}")
        ok &= bool(val)
    print("任意:")
    for k, val in opt.items():
        print(f"  {'OK ' if val else '-- '} {k}: {val or '未導入（スキップ/代替で動作）'}")
    print("未実装（スキップのみ）: OCR / ASR / layout bbox / ストーリー構造の自動測定")
    return 0 if ok else 1


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="python3 -m scripts.video_reference", description="参考動画の演出分析・再利用・品質検査")
    sub = ap.add_subparsers(dest="cmd", required=True)

    p = sub.add_parser("analyze", help="ローカル動画を分析して job-dir に成果物を出力")
    p.add_argument("--input", type=Path, required=True, help="ローカル動画ファイル（URL は不可）")
    p.add_argument("--out", type=Path, required=True, help="job-dir（例: artifacts/video-reference/<name>）")
    g = p.add_mutually_exclusive_group()
    g.add_argument("--rights-confirmed", action="store_true", help="利用権を本人が確認済み")
    g.add_argument("--synthetic", action="store_true", help="自作の合成動画")
    p.add_argument("--source-id")
    p.add_argument("--source-url", help="出典 URL（メタデータとして記録するだけ。取得はしない）")
    p.add_argument("--overrides", type=Path, help='境界の手動修正 JSON {"add_ms":[],"remove_ms":[],"types":{}}')
    p.add_argument("--detector", choices=["builtin", "pyscenedetect"], default="builtin")
    p.add_argument("--threshold", type=float, default=3.0, help="適応しきい値（近傍平均比）")
    p.add_argument("--min-content", type=float, default=0.06, help="境界とみなす最小フレーム差 (0-1)")
    p.add_argument("--min-cut-frames", type=int, default=1)
    p.add_argument("--dense", action="store_true", help="25%%/75%% のフレームも抽出")
    p.add_argument("--frame-width", type=int, default=360)
    p.add_argument("--silence-db", type=float, default=-50.0)
    p.add_argument("--silence-min", type=float, default=0.3)
    p.add_argument("--no-motion", action="store_true")
    p.add_argument("--force", action="store_true", help="キャッシュを使わず全ステージ再実行")
    p.set_defaults(fn=cmd_analyze)

    p = sub.add_parser("validate", help="analysis.json を schema と整合性で検証")
    p.add_argument("analysis", type=Path)
    p.add_argument("--check-files", action="store_true")
    p.set_defaults(fn=cmd_validate)

    p = sub.add_parser("synth", help="テスト用の合成動画を作る")
    from .synth import PRESETS

    p.add_argument("--preset", choices=sorted(PRESETS), default="basic")
    p.add_argument("--out", type=Path, required=True)
    p.set_defaults(fn=cmd_synth)

    p = sub.add_parser("plan", help="分析のプリセット + 独自台本 → Remotion 用タイムライン")
    p.add_argument("--analysis", type=Path, required=True)
    p.add_argument("--script", type=Path, required=True, help="独自台本 JSON（docs/video-reference/examples/demo-script.json 参照）")
    p.add_argument("--fps", type=int, default=None)
    p.add_argument("--out", type=Path, required=True)
    p.set_defaults(fn=cmd_plan)

    p = sub.add_parser("review", help="完成動画を計画と照合して品質レポートを作る")
    p.add_argument("--video", type=Path, required=True)
    p.add_argument("--plan", type=Path, required=True)
    p.add_argument("--out", type=Path, required=True)
    p.add_argument("--reference", type=Path, help="比較する参考動画の job-dir（任意）")
    p.set_defaults(fn=cmd_review)

    p = sub.add_parser("doctor", help="依存ツールの確認")
    p.set_defaults(fn=cmd_doctor)

    a = ap.parse_args(argv)
    return a.fn(a)


if __name__ == "__main__":
    sys.exit(main())
