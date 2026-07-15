from __future__ import annotations

import json
import os
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any

from app.core.schemas import AgentResult, Evidence, FrameRef
from app.services.vision_agent import _clean_config_value, _clamp_confidence, _image_to_data_url, _parse_json_object, _string_list


def analyze_ocr(
    task_id: str,
    frames: list[FrameRef],
    enabled: bool = False,
    api_key: str | None = None,
    model: str | None = None,
    api_base: str | None = None,
) -> AgentResult:
    if not enabled:
        return AgentResult(
            modality="ocr",
            summary="本次未开启增强文字识别（OCR）。如需提取屏幕、黑板或图片中的文字，可在前端打开 OCR 开关。",
            texts=[],
            evidence=[],
            confidence=1.0,
            metadata={"task_id": task_id, "mode": "disabled"},
        )

    if not frames:
        return AgentResult(
            modality="ocr",
            summary="没有可用于 OCR 的关键帧。",
            evidence=[],
            confidence=1.0,
            metadata={"task_id": task_id, "mode": "skipped"},
        )

    model_result = _analyze_ocr_with_configured_model(
        task_id=task_id,
        frames=frames,
        api_key=api_key,
        model=model,
        api_base=api_base,
    )
    if model_result is not None:
        return model_result

    return _adapter_pending_result(task_id, frames)


def _analyze_ocr_with_configured_model(
    task_id: str,
    frames: list[FrameRef],
    api_key: str | None = None,
    model: str | None = None,
    api_base: str | None = None,
) -> AgentResult | None:
    request_api_key = _clean_config_value(api_key)
    request_model = _clean_config_value(model)
    request_api_base = _clean_config_value(api_base)
    api_key = request_api_key or os.getenv("SCENEMIND_VISION_API_KEY")
    model = request_model or os.getenv("SCENEMIND_VISION_MODEL")
    if not api_key or not model:
        return None

    frame = frames[0]
    if not frame.path:
        return None

    base_url = (request_api_base or os.getenv("SCENEMIND_VISION_API_BASE", "https://api.openai.com/v1")).rstrip("/")
    endpoint = f"{base_url}/chat/completions"
    prompt = (
        "你是 SceneMind 的 OCR 模块。请只提取图片中肉眼可见的文字，不要补写、不要翻译、"
        "不要判断异常或风险。返回 JSON，字段包括：summary, texts, confidence。"
        "texts 是字符串数组，按画面中从上到下、从左到右的顺序列出识别到的文字。"
        "如果画面中没有可读文字，texts 返回空数组，并在 summary 中说明未识别到清晰文字。"
    )

    try:
        payload = {
            "model": model,
            "temperature": 0.0,
            "response_format": {"type": "json_object"},
            "messages": [
                {
                    "role": "system",
                    "content": "你负责保守、准确地提取图片文字。",
                },
                {
                    "role": "user",
                    "content": [
                        {"type": "text", "text": prompt},
                        {"type": "image_url", "image_url": {"url": _image_to_data_url(Path(frame.path))}},
                    ],
                },
            ],
        }
        request = urllib.request.Request(
            endpoint,
            data=json.dumps(payload).encode("utf-8"),
            headers={
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json",
            },
            method="POST",
        )
        with urllib.request.urlopen(request, timeout=45) as response:
            response_data = json.loads(response.read().decode("utf-8"))
        content = response_data["choices"][0]["message"]["content"]
        parsed = _parse_json_object(content)
    except (KeyError, IndexError, OSError, urllib.error.URLError, json.JSONDecodeError) as exc:
        fallback = _adapter_pending_result(task_id, frames)
        fallback.metadata["ocr_model_error"] = str(exc)
        return fallback

    texts = _string_list(parsed.get("texts"))
    summary = str(parsed.get("summary") or _summary_from_texts(texts))
    confidence = _clamp_confidence(parsed.get("confidence"), default=0.72 if texts else 0.5)

    return AgentResult(
        modality="ocr",
        summary=summary,
        texts=texts,
        evidence=[
            Evidence(
                type="ocr",
                content=_evidence_content(texts, summary),
                source=frame.url,
                confidence=confidence,
                timestamp=frame.timestamp,
            )
        ],
        confidence=confidence,
        metadata={
            "task_id": task_id,
            "mode": "vision_model_ocr",
            "model": model,
            "api_base": base_url,
            "config_source": "request" if request_api_key else "environment",
            "frame_id": frame.frame_id,
        },
    )


def _adapter_pending_result(task_id: str, frames: list[FrameRef]) -> AgentResult:
    return AgentResult(
        modality="ocr",
        summary="当前 OCR 未启用真实模型。可填写视觉模型配置，或后续替换为 PaddleOCR/EasyOCR。",
        texts=[],
        evidence=[
            Evidence(
                type="ocr",
                content="OCR 模块占位：已获取关键帧，但本次未启用真实 OCR。",
                source=frames[0].url,
                confidence=0.3,
            )
        ],
        confidence=0.3,
        metadata={"task_id": task_id, "mode": "adapter_pending"},
    )


def _summary_from_texts(texts: list[str]) -> str:
    if not texts:
        return "未识别到清晰可读的画面文字。"
    preview = "；".join(texts[:5])
    if len(texts) > 5:
        preview += " 等"
    return f"OCR 识别到 {len(texts)} 条画面文字：{preview}。"


def _evidence_content(texts: list[str], summary: str) -> str:
    if not texts:
        return summary
    return "OCR 基于关键帧识别到文字：" + "；".join(texts)
