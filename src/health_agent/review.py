"""Dietitian review gate.

Yellow and red reports must be reviewed 100% before sending; green
reports are sampled. The code refuses to mark a report "ready to send"
unless a reviewer name is recorded.
"""

REQUIRED_REVIEW_LEVELS = {"yellow", "red"}


def review(level: str, reviewer: str | None) -> dict:
    if level in REQUIRED_REVIEW_LEVELS and not reviewer:
        return {"ready": False,
                "reason": "黄色、红色报告必须经营养师审核后才发送，请填写审核人。"}
    if not reviewer:
        return {"ready": False, "reason": "请填写审核人（注册营养师姓名）。"}
    return {"ready": True, "reason": f"已由 {reviewer} 审核，可发送。"}
