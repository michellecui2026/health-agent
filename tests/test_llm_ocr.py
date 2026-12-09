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


if __name__ == "__main__":
    unittest.main()
