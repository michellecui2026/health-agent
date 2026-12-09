"""Nutrition advice templates (B scenario)."""

BOUNDARY = "本报告为健康教育建议，不作诊断，不替代诊疗。药照医生说的吃，不要自己停改。"

ADVICE_LIBRARY = {
    "salt": "做菜少放盐：全天盐约一啤酒瓶盖（平盖），酱油、咸菜也算盐。",
    "staple": "主食粗细搭配：白米里掺一把杂粮，每餐主食约一拳头。",
    "fat": "肉少油腻：肥肉、动物油少吃，鱼、豆制品、瘦肉轮换吃。",
    "sugar_drink": "含糖饮料从每天 1 瓶改到每周不超过 1 次，口渴喝水。",
    "protein": "每餐都有一份蛋白：鸡蛋、豆腐、鱼或瘦肉，牙不好就选嫩豆腐、蒸蛋、鱼肉。",
    "vegetable": "蔬菜占盘子约一半，深色蔬菜每天都有一份。",
    "iron": "补铁先查原因：瘦肉、动物血、豆制品轮换吃，配点维生素 C，浓茶、咖啡不要跟正餐一起喝。",
}


def pick_priorities(answers, level, indicators=None):
    picks = []
    if indicators:
        keys = {r.get("key") for r in indicators if r.get("status") == "out_of_range"}
        if "hemoglobin" in keys:
            picks.append("iron")
    if answers.get("q5") in ("偏咸", "常吃咸菜、酱油"):
        picks.append("salt")
    if answers.get("q6") == "白米白面为主":
        picks.append("staple")
    if answers.get("q7") in ("肥肉、动物油常吃", "油炸食物常吃", "每天炒菜油偏多"):
        picks.append("fat")
    if answers.get("q8") == "含糖饮料每周多次":
        picks.append("sugar_drink")
    if answers.get("q10") in ("缺牙影响吃饭", "吞咽呛咳"):
        picks.append("protein")
    if len(picks) < 3:
        picks.append("vegetable")
    return picks[:3]


def render_report(name, level, reasons, priorities, reviewer="注册营养师"):
    lines = []
    if level == "red":
        lines.append("【先说怎么办】请尽快就医，不要等复查。营养建议在下面，不替代医生判断。")
    lines.append("结论：" + name + "，本次分层为" + level + "。")
    for r in reasons:
        lines.append("- " + r)
    lines.append("最重要的 3 件事（一次只改 3 个）：")
    for i, key in enumerate(priorities, 1):
        lines.append(str(i) + ". " + ADVICE_LIBRARY[key])
    lines.append("一天示例：早餐杂粮粥 + 鸡蛋 + 凉拌蔬菜；午餐二米饭 + 清蒸鱼 + 青菜；晚餐面条少油 + 豆腐 + 菌菇。")
    lines.append("审核：" + reviewer + " · " + BOUNDARY)
    return "\n".join(lines)
