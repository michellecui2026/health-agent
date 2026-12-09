"""Command line interface.

Screening (existing):
    python -m health_agent examples/b01.json --reviewer "注册营养师"

Report photo recognition (new):
    python -m health_agent read-report photo.jpg
    python -m health_agent read-report photo.jpg --llm
    python -m health_agent read-report photo.jpg --llm --out extracted.json

read-report prints the transcribed text and the parsed indicators,
and writes them to a JSON file for human checking. It does NOT
produce a health report by itself: check every value against the
original photo, fix the JSON, then run the screening command with
the corrected indicators.

LLM setup (do not put the key in code or in the repo):
    export HEALTH_AGENT_LLM_API_KEY=...
    export HEALTH_AGENT_LLM_BASE_URL=https://api.deepseek.com/v1  # optional
    export HEALTH_AGENT_LLM_MODEL=deepseek-chat                   # optional
"""

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from health_agent.advice import pick_priorities, render_report
from health_agent.indicators import check_indicator
from health_agent.llm import LLMClient
from health_agent.ocr import extract_text
from health_agent.questionnaire import validate_answers
from health_agent.report import parse_indicators
from health_agent.review import review
from health_agent.stratify import LEVEL_TEXT, stratify


def cmd_screen(args):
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
    priorities = pick_priorities(answers, level, indicators=results)
    report = render_report(data.get("name", "老人"), LEVEL_TEXT[level],
                           result["reasons"], priorities,
                           reviewer=args.reviewer or "注册营养师")
    if args.out:
        Path(args.out).write_text(report, encoding="utf-8")
        print(f"已写入 {args.out}")
    print(report)
    print(f"\n指标核对：{[r['key'] + ':' + r['status'] for r in results]}")
    return 0


def cmd_read_report(args):
    llm_client = None
    if args.llm:
        try:
            llm_client = LLMClient()
        except RuntimeError as e:
            print(str(e))
            return 2
    text, method = extract_text(args.image, llm_client)
    if method == "manual":
        print("本地没有装 Tesseract，也没有接大模型，无法识别照片。")
        print("请先装 Tesseract（见 docs/llm-ocr.md），或用 --llm 接大模型，")
        print("或直接按 docs/lao-nian-12-ti-wen-juan.md 手工录入指标。")
        return 2
    indicators = parse_indicators(text)
    checked = [check_indicator(e) for e in indicators]
    print(f"识别方式：{method}")
    print("--- 抄录原文（请逐行对照原照片核对） ---")
    print(text)
    print("--- 解析出的指标（缺参考范围的不要直接用） ---")
    for r in checked:
        print(f"{r['key']}: value={r.get('value')} ref={r.get('ref_low')}-{r.get('ref_high')} status={r['status']}")
    out = args.out or (Path(args.image).stem + ".extracted.json")
    Path(out).write_text(json.dumps(
        {"method": method, "text": text, "indicators": indicators},
        ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"\n已写入 {out}，核对改好后再跑筛查命令。")
    return 0


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    if argv and argv[0] == "read-report":
        parser = argparse.ArgumentParser(prog="health-agent read-report")
        parser.add_argument("image", help="照片路径，如 photo.jpg")
        parser.add_argument("--llm", action="store_true", help="用大模型视觉识别（需 API Key）")
        parser.add_argument("--out", default=None, help="写出的 JSON 文件")
        args = parser.parse_args(argv[1:])
        args.image = args.image
        return cmd_read_report(args)
    parser = argparse.ArgumentParser(prog="health-agent")
    parser.add_argument("input", help="JSON input file (see examples/b01.json)")
    parser.add_argument("--reviewer", default=None, help="审核人姓名（注册营养师）")
    parser.add_argument("--out", default=None, help="把报告写到这个文件")
    args = parser.parse_args(argv)
    return cmd_screen(args)


if __name__ == "__main__":
    raise SystemExit(main())
