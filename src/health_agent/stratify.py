"""Green / yellow / red stratification (B scenario).

Conservative rules only:
- RED: the user reports a red-flag symptom, or marks the case red,
  or reports self-adjusted medication. Red always means "seek medical
  care promptly" first; nutrition advice comes after, and never
  replaces a doctor's judgement.
- YELLOW: any supplied indicator is outside its report reference
  range, or weight / appetite / sleep has worsened.
- GREEN: everything supplied is in range and nothing above applies.

The code does not diagnose. "Out of range" is a report fact, not a
disease label.
"""

RED_SYMPTOMS = ["胸闷", "明显乏力", "水肿", "胸痛", "呼吸困难"]


def stratify(answers: dict, indicator_results: list[dict]) -> dict:
    reasons: list[str] = []
    level = "green"

    if answers.get("q3") == "自己调过药":
        level = "red"
        reasons.append("自行调药：请尽快咨询医生，药照医生说的吃，不要自己停改。")
    if answers.get("q3") == "近期住院过":
        level = "red"
        reasons.append("近期住院：以出院医嘱和复查时间为准。")

    symptoms = answers.get("symptoms", [])
    for s in symptoms if isinstance(symptoms, list) else []:
        if s in RED_SYMPTOMS:
            level = "red"
            reasons.append(f"出现不适主诉（{s}）：请尽快就医，不要等复查。")

    # 严重值红线（v0.3.1）：血红蛋白 <80 g/L 或血小板 <50×10^9/L，
    # 不管其他指标如何，一律判红，尽快就医 / 住院处理。
    for r in indicator_results:
        if r.get("key") == "hemoglobin" and r.get("value") is not None:
            try:
                if float(r["value"]) < 80:
                    level = "red"
                    reasons.append("血红蛋白低于 80 g/L：重度偏低，请尽快就医 / 住院处理。")
            except (TypeError, ValueError):
                pass
        if r.get("key") == "plt" and r.get("value") is not None:
            try:
                if float(r["value"]) < 50:
                    level = "red"
                    reasons.append("血小板低于 50×10^9/L：请尽快就医 / 住院处理，注意出血。")
            except (TypeError, ValueError):
                pass

    # 凝血红线（v0.3.0）：D-二聚体或纤维蛋白降解产物超出参考范围，
    # 不管其他指标如何，一律判红，尽快就医复核。
    for r in indicator_results:
        if r.get("key") in ("d_dimer", "fdp") and r.get("status") == "out_of_range":
            level = "red"
            reasons.append(
                f"{r.get('key')} 超出报告参考范围：请尽快就医，不要等复查，"
                "也不要自己停改正在吃的药。"
            )

    out = [r for r in indicator_results if r.get("status") == "out_of_range"]
    if out and level != "red":
        level = "yellow"
        names = "、".join(r.get("key", "") for r in out)
        reasons.append(f"有指标超出报告参考范围：{names}，先按医生定的时间复查。")

    if answers.get("q9") == "下降超过3公斤" and level == "green":
        level = "yellow"
        reasons.append("近半年体重下降超过 3 公斤，优先关注营养摄入与就医评估。")
    hgb_low = any(r.get("key") == "hemoglobin" and r.get("status") == "out_of_range"
                  for r in indicator_results)
    mcv_low = any(r.get("key") == "mcv" and r.get("status") == "out_of_range"
                  for r in indicator_results)
    if hgb_low and mcv_low:
        reasons.append("血红蛋白偏低且红细胞偏小：请医生查一下缺铁等原因，再谈补铁怎么吃。")
    if answers.get("q12") in ("食欲下降", "睡眠食欲都差") and level == "green":
        level = "yellow"
        reasons.append("食欲或睡眠变差，先看能不能吃得下、睡得好，再谈调整。")

    if level == "green":
        reasons.append("本次提供的指标在报告参考范围内或与上次持平，给保持建议与下次复查时间。")

    return {"level": level, "reasons": reasons}


LEVEL_TEXT = {
    "green": "绿色·稳定",
    "yellow": "黄色·关注",
    "red": "红色·尽快就医",
}
