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
        summary="当前版本保留 OCR 接口，但未接入真实 OCR。后续可在本模块替换为 PaddleOCR 或 EasyOCR。",
        texts=[],
        evidence=[
            Evidence(
                type="ocr",
                content="OCR 模块占位：已获取关键帧，等待接入 PaddleOCR/EasyOCR",
                source=frames[0].url,
                confidence=0.3,
            )
        ],
        confidence=0.3,
        metadata={"task_id": task_id, "mode": "adapter_pending"},
    )
