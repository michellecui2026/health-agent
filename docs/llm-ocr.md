# 接大模型与报告拍照识别

## 两种识别路线

1. **本地 OCR（优先，不上传数据）**
   装 Tesseract，支持中文：
   - macOS：`brew install tesseract tesseract-lang`
   - Ubuntu：`sudo apt install tesseract-ocr tesseract-ocr-chi-sim`
   - Windows：到 Tesseract 官网下载安装包，装好后把安装目录加到 PATH
   装好后直接跑，不用 Key：
   ```bash
   python -m health_agent read-report photo.jpg
   ```

2. **大模型视觉识别（备用，要 Key）**
   用 OpenAI 兼容接口，DeepSeek、通义千问、OpenAI 都行，只改环境变量：
   ```bash
   export HEALTH_AGENT_LLM_API_KEY=你的Key
   export HEALTH_AGENT_LLM_BASE_URL=https://api.deepseek.com/v1
   export HEALTH_AGENT_LLM_MODEL=deepseek-chat
   python -m health_agent read-report photo.jpg --llm
   ```
   Key 只能放环境变量，不要写进代码、不要提交到仓库、不要发在聊天里。

## 流程（必须人工核对）

```
照片 → read-report → extracted.json（抄录原文 + 解析出的指标）
     → 人逐行对照原照片改对 → 把改好的指标放进筛查 JSON
     → health-agent 筛查命令 → 营养师审核 → 再发给老人
```

`read-report` 本身不产生健康报告，只抄数。抄错一个数，分层就可能错，
所以缺参考范围的指标一律标“未识别清”，不猜数。

## 隐私

- 本地 OCR：照片不离开电脑，最安全。
- 大模型：发照片前先征得老人 / 子女同意，先把姓名、身份证号、电话、住址
  从照片里裁掉或打码。不要用真实报告去试公开的免费模型。
- 报告原图用后按事先说好的规则留存或删除，不要长期存在聊天记录里。

## 费用

大模型按量收费，视觉识别一张照片通常几分钱，具体以你选的模型定价为准。
本地 OCR 免费。
