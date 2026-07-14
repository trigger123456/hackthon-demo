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

    global_summary = "；".join(
        [
            "这是一个课堂内容识别任务",
            "视觉模块识别到教室相关人和物",
            "音频/OCR 模块按输入类型提供补充线索",
            "当前版本只做内容摘要，不输出异常判断或风险等级",
        ]
    )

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

