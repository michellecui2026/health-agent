"""LLM client (OpenAI-compatible, standard library only).

No API key is stored in this repo. Set it in the environment:
    HEALTH_AGENT_LLM_API_KEY=...
    HEALTH_AGENT_LLM_BASE_URL=https://api.deepseek.com/v1   # optional
    HEALTH_AGENT_LLM_MODEL=deepseek-chat                    # optional

Privacy: do not send a real report to a cloud LLM without the
elderly person / family consent, and redact name, ID number, phone
and address first. Local OCR (see ocr.py) is preferred for the
first pass; the LLM is for transcription / structuring, never for
diagnosis.
"""

import json
import os
import urllib.request


class LLMClient:
    def __init__(self, api_key=None, base_url=None, model=None, timeout=60):
        self.api_key = api_key or os.environ.get("HEALTH_AGENT_LLM_API_KEY")
        self.base_url = (base_url or os.environ.get(
            "HEALTH_AGENT_LLM_BASE_URL", "https://api.openai.com/v1")).rstrip("/")
        self.model = model or os.environ.get("HEALTH_AGENT_LLM_MODEL", "gpt-4o-mini")
        self.timeout = timeout
        if not self.api_key:
            raise RuntimeError(
                "没有找到大模型 API Key。请先设置环境变量 "
                "HEALTH_AGENT_LLM_API_KEY（不要把 Key 写进代码或仓库）。"
            )

    def chat(self, messages, temperature=0.0):
        body = json.dumps({
            "model": self.model,
            "temperature": temperature,
            "messages": messages,
        }).encode("utf-8")
        req = urllib.request.Request(
            self.base_url + "/chat/completions",
            data=body,
            headers={
                "Content-Type": "application/json",
                "Authorization": "Bearer " + self.api_key,
            },
            method="POST",
        )
        with urllib.request.urlopen(req, timeout=self.timeout) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        return data["choices"][0]["message"]["content"]


class MockLLMClient:
    """Test / offline stand-in. Returns a fixed transcription."""

    def __init__(self, text="空腹血糖 5.6 mmol/L 参考范围 3.9-6.1\n甘油三酯 2.1 mmol/L 参考范围 0-1.7"):
        self.text = text

    def chat(self, messages, temperature=0.0):
        return self.text
