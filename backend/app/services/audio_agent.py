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
        summary="当前版本使用 mock 音频结果，后续可接入 Whisper 或 faster-whisper。",
        transcript="检测到类似课堂讲解的人声内容。",
        events=[{"type": "speech", "description": "持续人声", "start": 0.0, "end": 15.0}],
        evidence=[
            Evidence(
                type="audio",
                content="mock 音频证据：检测到持续人声",
                source=str(input_path),
                confidence=0.55,
            )
        ],
        confidence=0.55,
        metadata={"task_id": task_id, "mode": "mock"},
    )

