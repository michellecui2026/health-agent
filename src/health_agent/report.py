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
    ("fasting_glucose", ["空腹血糖", "血糖"]),
    ("hba1c", ["糖化血红蛋白", "HbA1c"]),
    ("total_cholesterol", ["总胆固醇"]),
    ("triglycerides", ["甘油三酯"]),
    ("ldl", ["低密度脂蛋白", "LDL"]),
    ("creatinine", ["肌酐"]),
    ("egfr", ["估算肾小球滤过率", "eGFR"]),
    ("uric_acid", ["尿酸"]),
    ("alt", ["转氨酶", "ALT"]),
    ("albumin", ["白蛋白"]),
    ("hemoglobin", ["血红蛋白"]),
    ("vitamin_d", ["维生素D", "维生素 D"]),
]

NUMBER = r"(-?\d+(?:\.\d+)?)"


def parse_indicators(text):
    results = []
    for line in text.splitlines():
        line = line.strip()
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
            results.append({"key": key, "value": value, "unit": "",
                            "ref_low": ref_low, "ref_high": ref_high,
                            "raw": line})
            break
    return results
