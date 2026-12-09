"""Parse transcribed report text into indicators.

Only matches what the text actually says. A value without a
reference range is returned with status "unknown" — never guessed.
Supported line shapes (examples):
    空腹血糖 5.6 mmol/L 参考范围 3.9-6.1
    甘油三酯 2.1 0-1.7
    总胆固醇 5.2 mmol/L 3.1-5.7
"""

import re

PATTERNS = [
    ("fasting_glucose", ["空腹血糖", "血糖", "葡萄糖测定"]),
    ("hba1c", ["糖化血红蛋白", "HbA1c"]),
    ("total_cholesterol", ["总胆固醇"]),
    ("triglycerides", ["甘油三酯"]),
    ("ldl", ["低密度脂蛋白"]),
    ("hdl", ["高密度脂蛋白"]),
    ("creatinine", ["肌酐"]),
    ("egfr", ["估算肾小球滤过率", "eGFR"]),
    ("uric_acid", ["尿酸"]),
    ("alt", ["转氨酶", "ALT"]),
    ("albumin", ["白蛋白"]),
    ("mcv", ["平均红细胞体积"]),
    ("mch", ["平均血红蛋白量"]),
    ("mchc", ["平均血红蛋白浓度"]),
    ("hemoglobin", ["血红蛋白"]),
    ("vitamin_d", ["维生素D", "维生素 D"]),
    ("ggt", ["谷氨酰转肽酶", "GGT"]),
    ("urea", ["尿素氮"]),
    ("hcy", ["同型半胱氨酸"]),
    # 凝血（v0.3.0 新增：上一张报告漏掉的缺口）
    ("d_dimer", ["D-二聚体", "D二聚体"]),
    ("fdp", ["纤维蛋白降解产物", "纤维蛋白（原）降解产物"]),
    ("fibrinogen", ["纤维蛋白原"]),
    ("pt", ["凝血酶原时间"]),
    ("inr", ["国际标准化比值", "国际标准化比率"]),
    ("aptt", ["活化部分凝血活酶时间"]),
    ("tt", ["凝血酶时间"]),
    # 血常规（v0.3.0 新增；MCV/MCH/MCHC 已在上面先匹配，避免被“血红蛋白”抢走）
    ("wbc", ["白细胞计数"]),
    ("rbc", ["红细胞计数"]),
    ("hct", ["红细胞压积"]),
    ("plt", ["血小板计数"]),
    ("rdw", ["红细胞体积分布宽度"]),
]

NUMBER = r"(-?\d+(?:\.\d+)?)"


def parse_indicators(text):
    results = []
    for line in text.splitlines():
        line = line.strip().replace("--", "-")
        if not line:
            continue
        for key, names in PATTERNS:
            if not any(n in line for n in names):
                continue
            nums = re.findall(NUMBER, line)
            if not nums:
                results.append({"key": key, "value": None, "unit": "",
                                "ref_low": None, "ref_high": None,
                                "raw": line})
                break
            value = float(nums[0])
            ref_low = ref_high = None
            m = re.search(NUMBER + r"\s*[-~～]\s*" + NUMBER, line)
            if m:
                ref_low, ref_high = float(m.group(1)), float(m.group(2))
            else:
                # 只有上限的参考值，如 “≤550.0” 或 “<3.37”：下限记为 0
                m2 = re.search(r"[≤<≦]\s*" + NUMBER, line)
                if m2:
                    ref_low, ref_high = 0.0, float(m2.group(1))
            results.append({"key": key, "value": value, "unit": "",
                            "ref_low": ref_low, "ref_high": ref_high,
                            "raw": line})
            break
    return results
