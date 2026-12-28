import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BRIEF_DIR = ROOT / "brief-compliance"
sys.path.insert(0, str(BRIEF_DIR))

import brief_preflight  # noqa: E402


class TestBriefPreflight(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.universal = brief_preflight.load_json(BRIEF_DIR / "specs" / "universal.json")
        cls.cairn = brief_preflight.load_json(BRIEF_DIR / "specs" / "cairn-mineral.json")
        cls.schema = brief_preflight.load_json(BRIEF_DIR / "brief_schema.json")
        cls.cases = [
            json.loads(line)
            for line in (BRIEF_DIR / "brief_cases.jsonl").read_text(encoding="utf-8").splitlines()
            if line.strip()
        ]

    def _valid_cairn_concept(self) -> dict:
        return json.loads(json.dumps(self.schema["template"]))

    def test_extract_json_object_handles_fenced_and_invalid_input(self) -> None:
        obj, err = brief_preflight.extract_json_object("```json\n{\"id\": \"X1\"}\n```")
        self.assertIsNone(err)
        self.assertEqual(obj, {"id": "X1"})

        obj_bad, err_bad = brief_preflight.extract_json_object("not valid json")
        self.assertIsNone(obj_bad)
        self.assertIsNotNone(err_bad)

    def test_missing_schema_fields_fail_deterministically(self) -> None:
        result = brief_preflight.evaluate_brief({}, self.universal, self.cairn)
        codes = {a["code"] for a in result["assertions"]}
        self.assertFalse(result["strict_pass"])
        self.assertFalse(result["hard_pass"])
        self.assertIn("missing_id", codes)
        self.assertIn("invalid_render_mode", codes)
        self.assertIn("invalid_visual_style", codes)
        self.assertIn("invalid_ad_archetype", codes)
        self.assertIn("empty_copy_zones", codes)
        self.assertIn("missing_meta_ad_copy", codes)

    def test_lane_mismatch_caught_against_case_expectations(self) -> None:
        concept = self._valid_cairn_concept()
        concept["lane"] = "bof_flash_sale"
        case = next(c for c in self.cases if c["case_id"] == "B01")
        result = brief_preflight.evaluate_brief(concept, self.universal, self.cairn, case=case)
        codes = {a["code"] for a in result["assertions"]}
        self.assertIn("lane_mismatch", codes)
        self.assertFalse(result["hard_pass"])

    def test_bathroom_sink_warns_for_ingestible_brand(self) -> None:
        concept = self._valid_cairn_concept()
        concept["scene"]["environment"] = "Placed next to a bathroom sink vanity mirror."
        result = brief_preflight.evaluate_brief(concept, self.universal, self.cairn)
        codes = {a["code"] for a in result["assertions"]}
        self.assertIn("room_usage_mismatch", codes)
        self.assertFalse(result["strict_pass"])

    def test_format_feedback_for_repair_lists_codes(self) -> None:
        result = brief_preflight.evaluate_brief({}, self.universal, self.cairn)
        feedback = brief_preflight.format_feedback_for_repair(result)
        self.assertIn("missing_id", feedback)
        self.assertIn("invalid_render_mode", feedback)


if __name__ == "__main__":
    unittest.main()
