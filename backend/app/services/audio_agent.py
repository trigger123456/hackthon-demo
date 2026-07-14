from pathlib import Path

from app.core.schemas import AgentResult, Evidence


def analyze_audio(task_id: str, input_path: Path, input_type: str) -> AgentResult:
    if input_type != "video":
        return AgentResult(
            modality="audio",
            summary="图片输入没有音频内容。",
            evidence=[],
            confidence=1.0,
            metadata={"task_id": task_id, "mode": "skipped"},
        )

    return AgentResult(
        modality="audio",
        summary="当前版本保留音频分析接口，但未接入 Whisper。视频输入后续可在本模块提取音频并转写。",
        transcript="",
        events=[],
        evidence=[
            Evidence(
                type="audio",
                content="音频模块占位：已识别为视频输入，等待接入 Whisper/faster-whisper",
                source=str(input_path),
                confidence=0.3,
            )
        ],
        confidence=0.3,
        metadata={"task_id": task_id, "mode": "adapter_pending"},
    )
