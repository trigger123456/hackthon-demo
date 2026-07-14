from pathlib import Path

from app.core.schemas import AgentResult, Evidence, FrameRef


def analyze_vision(task_id: str, frames: list[FrameRef], input_path: Path) -> AgentResult:
    if frames:
        evidence_source = frames[0].url
        summary = "已获取关键帧。当前版本使用 mock 视觉结果，后续可替换为多模态大模型或 YOLO。"
    else:
        evidence_source = str(input_path)
        summary = "当前输入未生成关键帧。视频抽帧模块后续可接入 OpenCV 或 ffmpeg。"

    return AgentResult(
        modality="vision",
        summary=summary,
        scene_type="classroom",
        objects=["学生", "教师", "课桌", "投影屏幕"],
        actions=["坐在座位上", "前方讲解"],
        evidence=[
            Evidence(
                type="vision",
                content="mock 视觉证据：教室内有人、课桌和讲台区域",
                source=evidence_source,
                confidence=0.6,
            )
        ],
        confidence=0.6,
        metadata={"task_id": task_id, "mode": "mock"},
    )

