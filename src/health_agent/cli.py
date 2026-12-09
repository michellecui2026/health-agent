"""Command line interface.

Usage:
    python -m health_agent examples/b01.json --reviewer "注册营养师"
    python -m health_agent examples/b01.json --reviewer "注册营养师" --out out.txt

Input JSON shape:
{
  "name": "B01（虚构示例）",
  "answers": {"q1": ["高血压", "高血脂"], "q2": "5-10年", ...},
  "symptoms": [],
  "indicators": [
    {"key": "triglycerides", "value": 2.1, "unit": "mmol/L",
     "ref_low": 0.0, "ref_high": 1.7}
  ]
}

Reference ranges must come from the original report. Missing values
are left blank, never guessed.
"""

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from health_agent.advice import pick_priorities, render_report
from health_agent.indicators import check_indicator
from health_agent.questionnaire import validate_answers
from health_agent.review import review
from health_agent.stratify import LEVEL_TEXT, stratify


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(prog="health-agent")
    parser.add_argument("input", help="JSON input file (see examples/b01.json)")
    parser.add_argument("--reviewer", default=None, help="审核人姓名（注册营养师）")
    parser.add_argument("--out", default=None, help="把报告写到这个文件")
    args = parser.parse_args(argv)

    data = json.loads(Path(args.input).read_text(encoding="utf-8"))
    answers = data.get("answers", {})
    problems = validate_answers(answers)
    if problems:
        print("问卷有问题，先补全再跑：")
        for p in problems:
            print(f"- {p}")
        return 2

    results = [check_indicator(e) for e in data.get("indicators", [])]
    result = stratify(answers, results)
    level = result["level"]
    gate = review(level, args.reviewer)
    if not gate["ready"]:
        print(f"分层：{LEVEL_TEXT[level]}")
        print(f"未通过审核关：{gate['reason']}")
        return 3

    priorities = pick_priorities(answers, level)
    report = render_report(data.get("name", "老人"), LEVEL_TEXT[level],
                           result["reasons"], priorities,
                           reviewer=args.reviewer or "注册营养师")
    if args.out:
        Path(args.out).write_text(report, encoding="utf-8")
        print(f"已写入 {args.out}")
    print(report)
    print(f"\n指标核对：{[r['key'] + ':' + r['status'] for r in results]}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
