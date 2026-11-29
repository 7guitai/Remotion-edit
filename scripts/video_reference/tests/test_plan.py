import unittest

from scripts.video_reference.plan import frame_boundaries, make_plan

ANALYSIS = {
    "source": {"id": "x", "sha256": None, "rights_status": "synthetic"},
    "presets": [
        {"id": "cut-tempo", "type": "tempo", "parameters": {"median_ms": 1500}, "source_cut_ids": []},
        {"id": "motion-zoom-in-1", "type": "motion", "parameters": {"start_scale": 1.0, "end_scale": 1.2, "duration_ms": 900, "easing": "ease-out"}, "source_cut_ids": []},
        {"id": "motion-pan-content-left-2", "type": "motion", "parameters": {"dx": -0.5, "dy": 0.0, "duration_ms": 900, "easing": "linear"}, "source_cut_ids": []},
    ],
}


class TestTimeline(unittest.TestCase):
    def test_same_seconds_at_30_and_60(self):
        d = [1234, 777, 2001, 988]
        b30, b60 = frame_boundaries(d, 30), frame_boundaries(d, 60)
        self.assertEqual(b30[-1], round(sum(d) * 30 / 1000))
        self.assertEqual(b60[-1], round(sum(d) * 60 / 1000))
        for a, b in zip(b30, b60):
            self.assertLessEqual(abs(a / 30 - b / 60), 1 / 60 + 1e-9)

    def test_no_drift(self):
        b = frame_boundaries([333] * 100, 30)
        self.assertEqual(b[-1], round(33300 * 30 / 1000))
        self.assertTrue(all(x < y for x, y in zip(b, b[1:])))

    def test_reject_nonpositive(self):
        with self.assertRaises(ValueError):
            frame_boundaries([1000, 0], 30)

    def test_plan_continuity_and_presets(self):
        script = {"fps": 30, "cuts": [{"text": "a", "duration_ms": 2000}, {"text": "b"}, {"text": "c", "motion": "static"}]}
        p = make_plan(ANALYSIS, script)
        self.assertEqual([c["start_ms"] for c in p["cuts"]], [0, 2000, 3500])
        self.assertEqual(p["total_frames"], sum(c["duration_frames"] for c in p["cuts"]))
        self.assertEqual(p["cuts"][0]["motion"]["type"], "zoom")
        self.assertEqual(p["cuts"][1]["motion"]["type"], "pan")
        self.assertEqual(p["cuts"][1]["motion"]["dx"], -0.15)  # 画面切れ防止のクランプ
        self.assertEqual(p["cuts"][2]["motion"]["type"], "static")

    def test_target_duration(self):
        script = {"fps": 30, "target_duration_ms": 6001, "cuts": [{"text": "a"}, {"text": "b"}, {"text": "c"}]}
        p = make_plan(ANALYSIS, script)
        self.assertEqual(p["total_ms"], 6001)

    def test_too_short_for_fps(self):
        with self.assertRaises(ValueError):
            make_plan(ANALYSIS, {"fps": 30, "cuts": [{"text": "a", "duration_ms": 10}]})


if __name__ == "__main__":
    unittest.main()
