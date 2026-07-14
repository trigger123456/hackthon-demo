from __future__ import annotations

import base64
import json
import os
import re
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any

from app.core.schemas import AgentResult, Evidence, FrameRef


def analyze_vision(
    task_id: str,
    frames: list[FrameRef],
    input_path: Path,
    api_key: str | None = None,
    model: str | None = None,
    api_base: str | None = None,
) -> AgentResult:
    if not frames:
        return AgentResult(
            modality="vision",
            summary="当前输入未生成可分析的关键帧，视觉模块无法判断画面内容。",
            scene_type="unknown",
            objects=[],
            actions=[],
            evidence=[
                Evidence(
                    type="vision",
                    content="没有可用关键帧，未进行视觉内容识别。",
                    source=str(input_path),
                    confidence=0.0,
                )
            ],
            confidence=0.0,
            metadata={"task_id": task_id, "mode": "skipped"},
        )

    model_result = _analyze_with_configured_vision_model(
        task_id=task_id,
        frames=frames,
        api_key=api_key,
        model=model,
        api_base=api_base,
    )
    if model_result is not None:
        return model_result

    return _analyze_with_local_probe(task_id, frames)


def _analyze_with_configured_vision_model(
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
        "你是 SceneMind 的图片内容识别模块。请只描述画面中有证据支持的内容，"
        "不要输出异常判断、风险等级或安全建议。返回 JSON，字段包括："
        "summary, scene_type, objects, actions, events, confidence。"
        "objects 和 actions 使用中文短语数组；events 是数组，每项包含 type, description, timestamp, confidence。"
        "如果无法确定具体人物、物体或动作，请使用空数组或说明不确定。"
    )

    try:
        data_url = _image_to_data_url(Path(frame.path))
        payload = {
            "model": model,
            "temperature": 0.1,
            "response_format": {"type": "json_object"},
            "messages": [
                {
                    "role": "system",
                    "content": "你负责稳定、保守、可解释的图片内容识别。",
                },
                {
                    "role": "user",
                    "content": [
                        {"type": "text", "text": prompt},
                        {"type": "image_url", "image_url": {"url": data_url}},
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
        local_result = _analyze_with_local_probe(task_id, frames)
        local_result.metadata["vision_model_error"] = str(exc)
        return local_result

    summary = str(parsed.get("summary") or "视觉模型已完成图片内容识别，但没有返回摘要。")
    scene_type = str(parsed.get("scene_type") or "unknown")
    objects = _string_list(parsed.get("objects"))
    actions = _string_list(parsed.get("actions"))
    events = parsed.get("events") if isinstance(parsed.get("events"), list) else []
    confidence = _clamp_confidence(parsed.get("confidence"), default=0.75)

    return AgentResult(
        modality="vision",
        summary=summary,
        scene_type=scene_type,
        objects=objects,
        actions=actions,
        events=events,
        evidence=[
            Evidence(
                type="vision",
                content=f"视觉模型基于关键帧给出内容识别：{summary}",
                source=frame.url,
                confidence=confidence,
                timestamp=frame.timestamp,
            )
        ],
        confidence=confidence,
        metadata={
            "task_id": task_id,
            "mode": "vision_model",
            "model": model,
            "api_base": base_url,
            "config_source": "request" if request_api_key else "environment",
            "frame_id": frame.frame_id,
        },
    )


def _analyze_with_local_probe(task_id: str, frames: list[FrameRef]) -> AgentResult:
    frame = frames[0]
    image_meta = _inspect_image(frame)
    quality_items = _quality_summary_items(image_meta)
    summary = (
        "已完成本地图片预检："
        + "，".join(quality_items)
        + "。当前未配置真实视觉模型，因此不猜测具体人物、物体、场景或动作。"
    )

    return AgentResult(
        modality="vision",
        summary=summary,
        scene_type="unknown",
        objects=[],
        actions=[],
        events=[],
        evidence=[
            Evidence(
                type="vision",
                content="本地预检只基于图片尺寸、亮度、对比度、色彩和边缘密度，不能替代真实图片内容识别。",
                source=frame.url,
                confidence=0.25,
                timestamp=frame.timestamp,
            )
        ],
        confidence=0.25,
        metadata={
            "task_id": task_id,
            "mode": "local_probe",
            "frame_id": frame.frame_id,
            **image_meta,
        },
    )


def _inspect_image(frame: FrameRef) -> dict[str, Any]:
    if not frame.path:
        return {}

    try:
        from PIL import Image, ImageFilter, ImageStat

        with Image.open(frame.path) as image:
            rgb = image.convert("RGB")
            gray = rgb.convert("L")
            stat = ImageStat.Stat(gray)
            brightness = float(stat.mean[0])
            contrast = float(stat.stddev[0])

            small = rgb.resize((1, 1))
            dominant = small.getpixel((0, 0))
            dominant_name = _name_color(dominant)

            edge_image = gray.resize((256, max(1, round(gray.height * 256 / gray.width)))).filter(ImageFilter.FIND_EDGES)
            edge_stat = ImageStat.Stat(edge_image)
            edge_density = min(1.0, float(edge_stat.mean[0]) / 64.0)

            return {
                "width": image.width,
                "height": image.height,
                "format": image.format,
                "orientation": _orientation(image.width, image.height),
                "brightness": round(brightness / 255.0, 3),
                "contrast": round(contrast / 128.0, 3),
                "dominant_color": dominant_name,
                "edge_density": round(edge_density, 3),
            }
    except Exception as exc:  # pragma: no cover - best-effort metadata only
        return {"image_probe_error": str(exc)}


def _quality_summary_items(meta: dict[str, Any]) -> list[str]:
    if "image_probe_error" in meta:
        return [f"图片基础信息读取失败（{meta['image_probe_error']}）"]

    items = [
        f"尺寸 {meta.get('width', '?')}x{meta.get('height', '?')}",
        f"{meta.get('orientation', '未知方向')}",
        f"主色调偏{meta.get('dominant_color', '未知')}",
    ]

    brightness = float(meta.get("brightness") or 0.0)
    if brightness < 0.25:
        items.append("画面较暗")
    elif brightness > 0.75:
        items.append("画面较亮")
    else:
        items.append("亮度适中")

    edge_density = float(meta.get("edge_density") or 0.0)
    if edge_density > 0.45:
        items.append("细节和边缘较多")
    elif edge_density < 0.15:
        items.append("画面结构较简单")
    else:
        items.append("边缘复杂度中等")

    return items


def _image_to_data_url(path: Path) -> str:
    suffix = path.suffix.lower()
    mime = {
        ".jpg": "image/jpeg",
        ".jpeg": "image/jpeg",
        ".png": "image/png",
        ".webp": "image/webp",
        ".bmp": "image/bmp",
    }.get(suffix, "image/jpeg")
    encoded = base64.b64encode(path.read_bytes()).decode("ascii")
    return f"data:{mime};base64,{encoded}"


def _parse_json_object(content: str) -> dict[str, Any]:
    try:
        return json.loads(content)
    except json.JSONDecodeError:
        match = re.search(r"\{.*\}", content, flags=re.S)
        if not match:
            raise
        return json.loads(match.group(0))


def _string_list(value: Any) -> list[str]:
    if not isinstance(value, list):
        return []
    return [str(item).strip() for item in value if str(item).strip()]


def _clamp_confidence(value: Any, default: float) -> float:
    try:
        confidence = float(value)
    except (TypeError, ValueError):
        return default
    return max(0.0, min(1.0, confidence))


def _clean_config_value(value: str | None) -> str | None:
    if value is None:
        return None
    cleaned = value.strip()
    return cleaned or None


def _orientation(width: int, height: int) -> str:
    if width > height * 1.15:
        return "横向图片"
    if height > width * 1.15:
        return "竖向图片"
    return "接近正方形图片"


def _name_color(rgb: tuple[int, int, int]) -> str:
    r, g, b = rgb
    if max(rgb) < 50:
        return "黑色/深色"
    if min(rgb) > 210:
        return "白色/浅色"
    if abs(r - g) < 18 and abs(g - b) < 18:
        return "灰色"
    if r > g + 35 and r > b + 35:
        return "红色"
    if g > r + 35 and g > b + 35:
        return "绿色"
    if b > r + 35 and b > g + 35:
        return "蓝色"
    if r > 160 and g > 130 and b < 100:
        return "黄色/暖色"
    return "混合色"
