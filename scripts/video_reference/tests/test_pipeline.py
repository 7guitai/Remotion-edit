"""合成動画による統合テスト（ffmpeg 必須）。"""
import json
import shutil
import tempfile
import unittest
from pathlib import Path

from scripts.video_reference.__main__ import main
from scripts.video_reference.motion import have_cv2
from scripts.video_reference.synth import synth
from scripts.video_reference.validate import validate

HAVE_FFMPEG = bool(shutil.which("ffmpeg") and shutil.which("ffprobe"))
TOL_MS = 2 * 1000 / 30  # 合成 CFR の許容差 2 フレーム


@unittest.skipUnless(HAVE_FFMPEG, "ffmpeg/ffprobe が必要")
class TestPipeline(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = Path(tempfile.mkdtemp(prefix="vr_test_")) / "日本語 パス"
        cls.tmp.mkdir(parents=True)

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp.parent, ignore_errors=True)

    def analyze(self, preset, *extra):
        video = self.tmp / f"{preset}.mp4"
        truth = synth(preset, video)
        job = self.tmp / f"job-{preset}"
        code = main(["analyze", "--input", str(video), "--out", str(job), "--synthetic", *extra])
        a = json.loads((job / "analysis.json").read_text(encoding="utf-8")) if (job / "analysis.json").exists() else None
        return code, truth, job, a

    def assertBoundaries(self, a, truth):
        got = [c["start_ms"] for c in a["cuts"][1:]]
        self.assertEqual(len(got), len(truth["boundaries_ms"]), got)
        for g, t in zip(got, truth["boundaries_ms"]):
            self.assertLessEqual(abs(g - t), TOL_MS)

    def test_basic(self):
        code, truth, job, a = self.analyze("basic")
        self.assertEqual(code, 0)
        self.assertEqual(validate(a, job), [])
        self.assertBoundaries(a, truth)
        self.assertEqual(a["cuts"][0]["start_ms"], 0)
        self.assertEqual(a["cuts"][-1]["end_ms"], a["video"]["duration_ms"])
        self.assertEqual(a["video"]["duration_ms"], 6000)
        self.assertEqual((a["video"]["width"], a["video"]["height"], a["video"]["fps_num"]), (360, 640, 30))
        self.assertTrue((job / "contact-sheet.png").exists())
        self.assertTrue((job / "report.md").exists())
        self.assertIsNotNone(a["audio_summary"]["integrated_lufs"])
        m = json.loads((job / "manifest.json").read_text(encoding="utf-8"))
        self.assertEqual(m["result"], "success")
        self.assertEqual(m["input"]["sha256"], a["source"]["sha256"])
        kinds = [o["attributes"]["classification"] for c in a["cuts"] for o in c["observations"] if o["kind"] == "global-motion"]
        if have_cv2():
            self.assertEqual(kinds[0], "static")
            self.assertEqual(kinds[1], "zoom-in")
        self.assertTrue(kinds[2].startswith("pan"))
        # 再実行はキャッシュを使う
        main(["analyze", "--input", str(self.tmp / "basic.mp4"), "--out", str(job), "--synthetic"])
        m = json.loads((job / "manifest.json").read_text(encoding="utf-8"))
        self.assertTrue(m["stages"]["detect"]["cached"])
        self.assertTrue(m["stages"]["frames"]["cached"])

    def test_fade(self):
        code, truth, job, a = self.analyze("fade")
        self.assertEqual(code, 0)
        self.assertBoundaries(a, truth)
        self.assertEqual(a["cuts"][1]["boundary_type"], "fade")

    def test_subtitle_only_change_is_not_cut(self):
        code, truth, job, a = self.analyze("subtitle-only")
        self.assertEqual(code, 0)
        self.assertEqual(len(a["cuts"]), 1)

    def test_short_cut(self):
        code, truth, job, a = self.analyze("short-cut")
        self.assertBoundaries(a, truth)

    def test_single_and_still(self):
        for p in ("single", "still"):
            code, truth, job, a = self.analyze(p)
            self.assertEqual(code, 0)
            self.assertEqual(len(a["cuts"]), 1)
            self.assertEqual(validate(a, job), [])

    def test_no_audio(self):
        code, truth, job, a = self.analyze("no-audio")
        self.assertEqual(code, 0)
        self.assertFalse(a["video"]["has_audio"])
        self.assertIsNone(a["audio_summary"])
        m = json.loads((job / "manifest.json").read_text(encoding="utf-8"))
        self.assertEqual(m["stages"]["audio"]["status"], "skipped")

    def test_vfr(self):
        code, truth, job, a = self.analyze("vfr")
        self.assertEqual(code, 0)
        self.assertTrue(a["video"]["vfr"])
        self.assertEqual(validate(a, job), [])
        self.assertBoundaries(a, truth)

    def test_corrupt(self):
        code, truth, job, a = self.analyze("corrupt")
        self.assertEqual(code, 1)
        self.assertIsNone(a)
        m = json.loads((job / "manifest.json").read_text(encoding="utf-8"))
        self.assertEqual(m["stages"]["probe"]["status"], "failed")
        self.assertTrue((job / "report.md").exists())

    def test_overrides(self):
        video = self.tmp / "ov.mp4"
        synth("basic", video)
        ov = self.tmp / "ov.json"
        ov.write_text(json.dumps({"remove_ms": [4000], "add_ms": [1000]}), encoding="utf-8")
        job = self.tmp / "job-ov"
        self.assertEqual(main(["analyze", "--input", str(video), "--out", str(job), "--synthetic", "--overrides", str(ov)]), 0)
        a = json.loads((job / "analysis.json").read_text(encoding="utf-8"))
        self.assertEqual([c["start_ms"] for c in a["cuts"]], [0, 1000, 2000])
        self.assertEqual(a["cuts"][1]["evidence"]["method"], "manual override")

    def test_requires_rights_flag(self):
        video = self.tmp / "r.mp4"
        synth("still", video)
        self.assertEqual(main(["analyze", "--input", str(video), "--out", str(self.tmp / "job-r")]), 2)

    def test_plan_and_review_roundtrip(self):
        """分析 → plan → 計画どおりの合成動画 → review の強制ゲートが通る。"""
        code, truth, job, a = self.analyze("no-audio")
        from scripts.video_reference.plan import make_plan
        from scripts.video_reference.review import review

        plan = make_plan(a, {"fps": 30, "width": 360, "height": 640,
                             "cuts": [{"text": "x", "duration_ms": 2000}] * 3})
        r = review(self.tmp / "no-audio.mp4", plan, self.tmp / "review", reference_job=job)
        self.assertTrue(r["gates_passed"], r["gates"])
        self.assertEqual(r["verdict"], "CONDITIONAL")
        self.assertIsNone(r["total_score"])
        self.assertTrue((self.tmp / "review" / "quality-report.md").exists())


if __name__ == "__main__":
    unittest.main()
