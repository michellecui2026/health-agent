"""Report photo recognition (OCR).

Three routes, in order:
1. Local OCR with Tesseract (if installed): `tesseract photo.jpg stdout --psm 6 -l chi_sim+eng`
   No data leaves the computer. Install: macOS `brew install tesseract tesseract-lang`,
   Ubuntu `sudo apt install tesseract-ocr tesseract-ocr-chi-sim`.
2. LLM vision (if an LLM client is given): send the photo to a vision
   model and ask it to transcribe numbers exactly, never guess.
3. Manual entry: if neither is available, the CLI tells the user to
   type the values in — the parser in report.py still applies.

Transcription is never trusted blindly. The extracted text must be
checked by a human against the original photo before any indicator
is used (see report.py).
"""

import base64
import shutil
import subprocess
from pathlib import Path


def local_ocr(path):
    """Run Tesseract if available. Returns text, or None if unavailable."""
    if not shutil.which("tesseract"):
        return None
    result = subprocess.run(
        ["tesseract", str(path), "stdout", "--psm", "6", "-l", "chi_sim+eng"],
        capture_output=True, text=True, timeout=120,
    )
    if result.returncode != 0:
        return None
    return result.stdout


def llm_vision_transcribe(path, client):
    """Ask a vision-capable LLM to transcribe the report photo exactly."""
    data = base64.b64encode(Path(path).read_bytes()).decode("ascii")
    suffix = Path(path).suffix.lower()
    mime = "image/png" if suffix == ".png" else "image/jpeg"
    messages = [
        {"role": "system", "content": (
            "你是体检报告抄录员。只抄录照片里能看清的指标名、数值、单位和参考范围，"
            "一行一个。看不清的写“未识别清”，不要猜数，不要诊断，不要给建议。"
        )},
        {"role": "user", "content": [
            {"type": "text", "text": "请抄录这张体检报告里的全部指标。"},
            {"type": "image_url", "image_url": {"url": f"data:{mime};base64,{data}"}},
        ]},
    ]
    return client.chat(messages)


def extract_text(path, llm_client=None):
    """Return (text, method). method is 'tesseract', 'llm-vision', or 'manual'."""
    text = local_ocr(path)
    if text and text.strip():
        return text, "tesseract"
    if llm_client is not None:
        return llm_vision_transcribe(path, llm_client), "llm-vision"
    return "", "manual"
