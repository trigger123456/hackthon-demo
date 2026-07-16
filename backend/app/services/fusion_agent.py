from app.core.schemas import AgentResult, FusionResult


def fuse_agent_results(task_id: str, agent_results: list[AgentResult]) -> FusionResult:
    scene_type = next((item.scene_type for item in agent_results if item.scene_type), "unknown")
    content_items: list[str] = []

    for result in agent_results:
        if result.summary:
            content_items.append(f"{result.modality}: {result.summary}")
        content_items.extend([f"object: {item}" for item in result.objects])
        content_items.extend([f"action: {item}" for item in result.actions])
        content_items.extend([f"text: {item}" for item in result.texts])
        if result.transcript:
            content_items.append(f"transcript: {result.transcript}")

    visual = next((item for item in agent_results if item.modality == "vision"), None)
    audio = next((item for item in agent_results if item.modality == "audio"), None)
    ocr = next((item for item in agent_results if item.modality == "ocr"), None)

    parts = ["当前任务已完成多模态内容识别框架流程"]
    if visual and visual.objects:
        parts.append("视觉模块给出了场景、人物/物体和基础动作摘要")
    if audio and audio.transcript:
        parts.append("音频模块提供了语音转写")
    elif audio and audio.events:
        parts.append("音频模块完成了基础声音检测")
    elif audio:
        parts.append("音频模块已按输入类型返回占位状态")
    if ocr and ocr.texts:
        parts.append("OCR 模块识别到了画面文字")
    elif ocr:
        parts.append("OCR 模块已按关键帧返回占位状态")
    parts.append("当前版本只做内容摘要，不输出异常判断或风险等级")

    global_summary = "；".join(parts)

    return FusionResult(
        task_id=task_id,
        scene_type=scene_type,
        global_summary=global_summary,
        content_items=content_items,
        timeline=[
            {
                "start": 0.0,
                "end": 15.0,
                "event": "课堂内容识别",
                "evidence": [result.modality for result in agent_results],
            }
        ],
        confidence=0.6,
    )
