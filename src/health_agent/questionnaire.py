"""B scenario: 12-question questionnaire.

Source: docs/lao-nian-12-ti-wen-juan.md
A child may answer on behalf of the parent; the proxy must be recorded.
Medication is recorded by category only.
"""

QUESTIONNAIRE_B = [
    {"id": "q1", "group": "病史", "text": "已确诊慢病（可多选）",
     "options": ["高血压", "糖尿病", "高血脂", "痛风", "肾病", "其他", "目前没有确诊"]},
    {"id": "q2", "group": "病史", "text": "确诊年限",
     "options": ["1年以内", "1-5年", "5-10年", "10年以上", "不适用"]},
    {"id": "q3", "group": "病史", "text": "近期是否住院或调药",
     "options": ["没有", "近期住院过", "医生调过药", "自己调过药"]},
    {"id": "q4", "group": "用药", "text": "目前用药类别（只记类别，可多选）",
     "options": ["降压药", "降糖药", "降脂药", "降尿酸药", "其他药", "不服药"]},
    {"id": "q5", "group": "饮食", "text": "口味咸淡与做饭放盐习惯",
     "options": ["清淡少盐", "适中", "偏咸", "常吃咸菜、酱油", "多在外吃、外卖"]},
    {"id": "q6", "group": "饮食", "text": "主食种类与量",
     "options": ["白米白面为主", "粗细搭配", "杂粮较多", "每餐约1拳头", "每餐超过1拳半", "每餐不到1拳头"]},
    {"id": "q7", "group": "饮食", "text": "吃肉 / 吃油习惯",
     "options": ["瘦肉、鱼、豆制品为主", "肥肉、动物油常吃", "油炸食物常吃", "每天炒菜油偏多"]},
    {"id": "q8", "group": "饮食", "text": "饮酒与含糖饮品",
     "options": ["不饮酒", "偶尔饮酒", "经常饮酒", "含糖饮料每周多次", "含糖饮料很少、从不"]},
    {"id": "q9", "group": "身体与生活", "text": "近半年体重变化",
     "options": ["基本稳定", "下降超过3公斤", "上升超过3公斤", "不清楚、没称过"]},
    {"id": "q10", "group": "身体与生活", "text": "牙齿 / 吞咽情况",
     "options": ["正常", "缺牙影响吃饭", "吞咽呛咳"]},
    {"id": "q11", "group": "身体与生活", "text": "活动能力",
     "options": ["能自由外出", "需扶杖、家人陪同", "大多在家", "卧床"]},
    {"id": "q12", "group": "身体与生活", "text": "睡眠与食欲变化",
     "options": ["睡眠食欲都好", "睡眠差", "食欲下降", "睡眠食欲都差"]},
]


def validate_answers(answers: dict) -> list[str]:
    """Return a list of problems; empty list means the answers are usable."""
    problems = []
    for q in QUESTIONNAIRE_B:
        value = answers.get(q["id"])
        if value is None:
            problems.append(f"{q['id']} 未填：{q['text']}")
            continue
        values = value if isinstance(value, list) else [value]
        for v in values:
            if v not in q["options"]:
                problems.append(f"{q['id']} 选项不在清单里：{v}")
    return problems
