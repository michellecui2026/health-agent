"""Report indicators (B scenario, 18 core indicators).

Rule from the plan: reference ranges must be copied from the original
report. The code never invents a cut-off. If a value or its reference
range is missing, the indicator is left blank as "未识别清，请核对".
An indicator is only flagged as "超出报告参考范围" when the supplied
value is outside the supplied reference range.
"""

INDICATORS_B = [
    # (key, group, name)
    ("fasting_glucose", "代谢", "空腹血糖"),
    ("hba1c", "代谢", "糖化血红蛋白"),
    ("total_cholesterol", "代谢", "总胆固醇"),
    ("triglycerides", "代谢", "甘油三酯"),
    ("ldl", "代谢", "低密度脂蛋白"),
    ("blood_pressure", "血压与肾", "血压"),
    ("creatinine", "血压与肾", "肌酐"),
    ("egfr", "血压与肾", "估算肾小球滤过率"),
    ("urine_protein", "血压与肾", "尿蛋白"),
    ("uric_acid", "血压与肾", "尿酸"),
    ("alt", "肝与营养", "转氨酶"),
    ("albumin", "肝与营养", "白蛋白"),
    ("hemoglobin", "肝与营养", "血红蛋白"),
    ("bmi_trend", "肝与营养", "体重 / BMI 趋势"),
    ("vitamin_d", "骨骼", "维生素 D"),
    ("bone_density", "骨骼", "骨密度"),
    # 凝血（v0.3.0 新增）
    ("d_dimer", "凝血", "D-二聚体"),
    ("fdp", "凝血", "纤维蛋白降解产物"),
    ("fibrinogen", "凝血", "纤维蛋白原"),
    ("pt", "凝血", "凝血酶原时间"),
    ("inr", "凝血", "国际标准化比值"),
    ("aptt", "凝血", "活化部分凝血活酶时间"),
    ("tt", "凝血", "凝血酶时间"),
    # 血常规（v0.3.0 新增）
    ("wbc", "血常规", "白细胞计数"),
    ("rbc", "血常规", "红细胞计数"),
    ("plt", "血常规", "血小板计数"),
    ("hct", "血常规", "红细胞压积"),
    ("mcv", "血常规", "平均红细胞体积"),
    ("mch", "血常规", "平均血红蛋白量"),
    ("mchc", "血常规", "平均血红蛋白浓度"),
    ("rdw", "血常规", "红细胞体积分布宽度"),
]

# The plan lists 18 core indicators across the four groups; the two
# additional slots are kept as free-text entries so a report with extra
# items (for example a second liver or kidney item) is not forced into
# the wrong group.
EXTRA_SLOTS = ["extra_1", "extra_2"]


def check_indicator(entry: dict) -> dict:
    """Check one indicator entry.

    entry: {"key": str, "value": float|str|None, "unit": str,
            "ref_low": float|None, "ref_high": float|None}
    Returns the entry plus "status": in_range | out_of_range | unknown.
    """
    value = entry.get("value")
    low = entry.get("ref_low")
    high = entry.get("ref_high")
    if value is None or low is None or high is None:
        return {**entry, "status": "unknown", "note": "未识别清，请核对"}
    try:
        v = float(value)
    except (TypeError, ValueError):
        return {**entry, "status": "unknown", "note": "未识别清，请核对"}
    if low <= v <= high:
        return {**entry, "status": "in_range", "note": "在报告参考范围内"}
    return {**entry, "status": "out_of_range", "note": "超出报告参考范围，请复核原报告"}
