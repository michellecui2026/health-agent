# health-agent 健康智能体

为特殊人群（老人、儿童）做健康筛查与报告解读、给出个人化、尤其是营养方面的建议。

定位：不复制通用健康问答，做窄而深的特殊群体 + 营养专业。
作者：注册营养师（中国营养学会）、小学校医，绍兴。

## 两个场景

- **A · 小学生营养筛查**：家长问卷 15 题 + 学生简版 5 题，身高体重、BMI、视力、龋齿，绿黄红分层，语言上不对孩子贴标签。
- **B · 老人慢病报告解读**：基础问卷 12 题 + 体检报告拍照上传，代谢、血压肾、肝营养、骨骼四组指标，绿黄红分层，红色先说就医提示。

首发建议：先跑通 A，同时 B 做 10–15 个家庭的小样本并行验证。用户在 2026-12-09 选择先跑通 B 小样本并行验证。

详见：

- `docs/jian-kang-zhi-neng-ti-gai-nian-mvp.md` — 一页概念与 MVP 方案
- `docs/shuang-chang-jing-xi-hua.md` — 双场景细化方案（问卷、指标、分层、建议模板）
- `docs/lao-nian-12-ti-wen-juan.md` — B 场景 12 题问卷（可直接做成企业微信收集表）

## 线下社区模式（进行中）

绍兴高端小区 + 柯桥平水别墅区，与物业合作定期进驻，提供免费低成本服务，建立联系后进入私域社群，科普健康知识的同时销售农产品、保健品。
首选镜湖大盘：元垄美好之城（1355 户，物业浙江垄业）。

注意：元垄美好之城住宅本身没有绿城康养人员；其颐乐会所是住宅会所。
单独的美好之城·大爱天下颐园国际颐养社区（约 5.5 万㎡，5 栋 6 层）由绿城康养运营，2025 年 6 月 7 日在镜湖开园，称绍兴首个 CCRC。

## 红线

1. 不诊断、不开药、不调药、不承诺疗效；红色分层只做转介提示。
2. 授权与最少收集：儿童须监护人授权，老人须本人或经授权的子女确认；不收与筛查无关的信息。
3. 特殊病种单独分层：糖尿病、肾病、痛风、食物过敏等不套通用模板，拿不准就转人工。
4. 每份建议须经营养师人工审核，落款审核人，并固定标注“健康教育建议，不替代诊疗”。
5. 保健品只卖有蓝帽子的，不说治病、降压、降糖；农产品先上，保健品后上。

## 代码（v0.2.0，B 场景先行 + 大模型与报告拍照识别）

```bash
python3 -m unittest discover -s tests -v
PYTHONPATH=src python3 -m health_agent examples/b01.json --reviewer "注册营养师"
# 报告拍照识别：先装 Tesseract（本地，不上传），或用 --llm 接大模型
PYTHONPATH=src python3 -m health_agent read-report photo.jpg
PYTHONPATH=src python3 -m health_agent read-report photo.jpg --llm
```

- `src/health_agent/questionnaire.py` — B 场景 12 题问卷与校验
- `src/health_agent/indicators.py` — 18 项核心指标核对（参考范围必须从原报告抄，缺了就留空不猜）
- `src/health_agent/stratify.py` — 绿 / 黄 / 红分层（红色先说就医）
- `src/health_agent/advice.py` — 建议模板（最多 3 个重点，给份量不给口号）
- `src/health_agent/review.py` — 审核关：黄、红色必须经营养师审核后才发送
- `src/health_agent/llm.py` — 大模型客户端（OpenAI 兼容，Key 只放环境变量）
- `src/health_agent/ocr.py` — 报告拍照识别（本地 Tesseract 优先，大模型视觉备用）
- `src/health_agent/report.py` — 抄录文本解析成指标（缺参考范围不猜数）
- `examples/b01.json` — 虚构示例，不对应真实老人
- `docs/llm-ocr.md` — 接大模型与拍照识别的安装、隐私、费用说明

## 状态

- 2026-12-09：一页概念 + MVP、双场景细化方案、B 小样本验证表已完成（PDF / 表格版在 Milo 的文件里，本仓库先放文字版）。
- 本仓库为文字版源文件，PDF 原件不在此推送（快照推送只支持 UTF-8 文本文件）。
