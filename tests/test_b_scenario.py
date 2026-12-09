"""Tests for the B scenario MVP. Run: python -m pytest tests -q
(or: python -m unittest discover -s tests -v)
No external dependencies; tests use the standard library only.
"""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from health_agent.advice import pick_priorities
from health_agent.indicators import check_indicator
from health_agent.questionnaire import validate_answers
from health_agent.review import review
from health_agent.stratify import stratify


class TestQuestionnaire(unittest.TestCase):
    def test_missing_answer_is_flagged(self):
        self.assertTrue(validate_answers({}))

    def test_unknown_option_is_flagged(self):
        self.assertTrue(validate_answers({"q1": ["不存在的病"]}))


class TestIndicators(unittest.TestCase):
    def test_missing_reference_is_unknown_not_guessed(self):
        r = check_indicator({"key": "ldl", "value": 3.0, "ref_low": None, "ref_high": None})
        self.assertEqual(r["status"], "unknown")

    def test_in_range(self):
        r = check_indicator({"key": "ldl", "value": 3.0, "ref_low": 0.0, "ref_high": 3.4})
        self.assertEqual(r["status"], "in_range")

    def test_out_of_range(self):
        r = check_indicator({"key": "triglycerides", "value": 2.1, "ref_low": 0.0, "ref_high": 1.7})
        self.assertEqual(r["status"], "out_of_range")


class TestStratifyAndReview(unittest.TestCase):
    def test_red_symptom_is_red(self):
        r = stratify({"q3": "没有", "symptoms": ["胸闷"]}, [])
        self.assertEqual(r["level"], "red")

    def test_self_adjusted_medication_is_red(self):
        r = stratify({"q3": "自己调过药"}, [])
        self.assertEqual(r["level"], "red")

    def test_yellow_needs_reviewer(self):
        self.assertFalse(review("yellow", None)["ready"])
        self.assertTrue(review("yellow", "注册营养师")["ready"])

    def test_at_most_three_priorities(self):
        answers = {"q5": "偏咸", "q6": "白米白面为主",
                   "q7": "肥肉、动物油常吃", "q8": "含糖饮料每周多次"}
        self.assertLessEqual(len(pick_priorities(answers, "yellow")), 3)


if __name__ == "__main__":
    unittest.main()
