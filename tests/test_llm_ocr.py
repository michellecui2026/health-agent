"""Tests for LLM + report photo recognition. No network, no API key."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from health_agent.llm import MockLLMClient
from health_agent.ocr import extract_text
from health_agent.report import parse_indicators


SAMPLE_TEXT = (
    "空腹血糖 5.6 mmol/L 参考范围 3.9-6.1\n"
    "甘油三酯 2.1 mmol/L 参考范围 0-1.7\n"
    "总胆固醇 5.2 mmol/L 参考范围 3.1-5.7\n"
    "血红蛋白 130 g/L\n"
)


class TestParse(unittest.TestCase):
    def test_values_and_ranges(self):
        out = {r["key"]: r for r in parse_indicators(SAMPLE_TEXT)}
        self.assertEqual(out["fasting_glucose"]["value"], 5.6)
        self.assertEqual(out["fasting_glucose"]["ref_low"], 3.9)
        self.assertEqual(out["fasting_glucose"]["ref_high"], 6.1)
        self.assertEqual(out["triglycerides"]["value"], 2.1)

    def test_missing_range_is_not_guessed(self):
        out = {r["key"]: r for r in parse_indicators(SAMPLE_TEXT)}
        self.assertIsNone(out["hemoglobin"]["ref_low"])
        self.assertIsNone(out["hemoglobin"]["ref_high"])

    def test_unreadable_line_is_not_invented(self):
        out = parse_indicators("看不清的一行\n")
        self.assertEqual(out, [])


class TestOCR(unittest.TestCase):
    def test_mock_llm_transcribes(self):
        client = MockLLMClient()
        self.assertIn("空腹血糖", client.chat([]))

    def test_no_ocr_no_llm_is_manual(self):
        # This machine has no tesseract; without an LLM client the
        # extractor must say manual, not pretend it read the photo.
        text, method = extract_text("nonexistent.jpg", llm_client=None)
        self.assertEqual(method, "manual")
        self.assertEqual(text, "")


class TestCoagulation(unittest.TestCase):
    def test_d_dimer_upper_only_range(self):
        out = {r["key"]: r for r in parse_indicators(
            "D-二聚体 5000.0 μg/L 参考范围 ≤550.0\n"
            "纤维蛋白降解产物 20000.0 μg/L 参考范围 ≤5000.0\n"
            "低密度脂蛋白胆固醇 3.01 mmol/L 参考值 <3.37\n")}
        self.assertEqual(out["d_dimer"]["ref_high"], 550.0)
        self.assertEqual(out["d_dimer"]["ref_low"], 0.0)
        self.assertEqual(out["fdp"]["value"], 20000.0)
        self.assertEqual(out["ldl"]["ref_high"], 3.37)

    def test_d_dimer_out_of_range_is_red(self):
        from health_agent.indicators import check_indicator
        from health_agent.stratify import stratify
        results = [check_indicator(e) for e in parse_indicators(
            "D-二聚体 5000.0 μg/L 参考范围 ≤550.0\n")]
        self.assertEqual(results[0]["status"], "out_of_range")
        self.assertEqual(stratify({"q3": "没有"}, results)["level"], "red")

    def test_anemia_pattern_is_yellow_with_reason(self):
        from health_agent.indicators import check_indicator
        from health_agent.stratify import stratify
        results = [check_indicator(e) for e in parse_indicators(
            "血红蛋白 110.00 g/L 参考值 115-150\n"
            "平均红细胞体积 78.00 fL 参考值 82-100\n")]
        r = stratify({"q3": "没有"}, results)
        self.assertEqual(r["level"], "yellow")
        self.assertTrue(any("血红蛋白偏低" in x for x in r["reasons"]))


class TestSevereValues(unittest.TestCase):
    def test_low_hemoglobin_or_platelet_is_red(self):
        from health_agent.indicators import check_indicator
        from health_agent.stratify import stratify
        results = [check_indicator(e) for e in parse_indicators(
            "血红蛋白 72.00 g/L 参考值 130-175\n"
            "血小板计数 27.00 10^9/L 参考值 125-350\n")]
        self.assertEqual(stratify({"q3": "没有"}, results)["level"], "red")


if __name__ == "__main__":
    unittest.main()
