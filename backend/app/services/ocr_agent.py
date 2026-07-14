from app.core.schemas import AgentResult, Evidence, FrameRef


def analyze_ocr(task_id: str, frames: list[FrameRef]) -> AgentResult:
    if not frames:
        return AgentResult(
            modality="ocr",
            summary="没有可用于 OCR 的关键帧。",
            evidence=[],
            confidence=1.0,
            metadata={"task_id": task_id, "mode": "skipped"},
        )

    return AgentResult(
        modality="ocr",
        summary="当前版本使用 mock OCR 结果，后续可接入 PaddleOCR 或 EasyOCR。",
        texts=["机器学习导论"],
        evidence=[
            Evidence(
                type="ocr",
                content="mock OCR 证据：识别到课程相关文字",
                source=frames[0].url,
                confidence=0.5,
            )
        ],
        confidence=0.5,
        metadata={"task_id": task_id, "mode": "mock"},
    )

