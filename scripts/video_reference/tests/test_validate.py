"""導入キットの tools/test_validate_analysis.py を移植 + 追加チェック。"""
import json
import unittest

from scripts.video_reference.common import REPO_ROOT
from scripts.video_reference.validate import validate

EXAMPLE = REPO_ROOT / "docs/video-reference/examples/analysis.example.json"


class TestValidation(unittest.TestCase):
    def setUp(self):
        self.data = json.loads(EXAMPLE.read_text(encoding="utf-8"))

    def test_example(self):
        self.assertEqual(validate(self.data), [])

    def test_gap(self):
        self.data["cuts"][1]["start_ms"] += 1
        self.assertTrue(validate(self.data))

    def test_overlap(self):
        self.data["cuts"][1]["start_ms"] -= 1
        self.assertTrue(validate(self.data))

    def test_duplicate(self):
        self.data["cuts"][1]["id"] = self.data["cuts"][0]["id"]
        self.assertTrue(validate(self.data))

    def test_frame_outside(self):
        self.data["cuts"][0]["frames"] = [{"time_ms": 2000, "path": "example.png"}]
        self.assertTrue(validate(self.data))

    def test_bad_schema(self):
        del self.data["video"]["duration_ms"]
        self.assertTrue(validate(self.data))

    def test_preset_reference(self):
        self.data["presets"][0]["source_cut_ids"] = ["missing"]
        self.assertTrue(validate(self.data))

    def test_end_mismatch(self):
        self.data["video"]["duration_ms"] = 6001
        self.assertTrue(validate(self.data))

    def test_first_not_start(self):
        self.data["cuts"][0]["boundary_type"] = "hard-cut"
        self.assertTrue(validate(self.data))

    def test_bbox_outside_frame(self):
        self.data["cuts"][0]["observations"][0]["bbox"] = {"x": 0.8, "y": 0.2, "w": 0.4, "h": 0.5}
        self.assertTrue(validate(self.data))

    def test_unknown_with_confidence(self):
        self.data["cuts"][0]["evidence"]["status"] = "unknown"
        self.assertTrue(validate(self.data))

    def test_real_requires_hash(self):
        self.data["source"]["is_example"] = False
        self.assertTrue(any("sha256" in e for e in validate(self.data)))

    def test_missing_frame_file(self, ):
        self.data["cuts"][0]["frames"] = [{"time_ms": 10, "path": "frames/nope.jpg"}]
        self.assertTrue(any("missing" in e for e in validate(self.data, EXAMPLE.parent)))


if __name__ == "__main__":
    unittest.main()
