from pathlib import Path
from shutil import copyfile

from app.core.config import settings
from app.core.schemas import FrameRef


def extract_frames(task_id: str, input_path: Path, input_type: str) -> list[FrameRef]:
    frame_dir = settings.data_dir / settings.tasks_dir_name / task_id / "frames"

    if input_type == "image":
        target = frame_dir / "frame_0001.jpg"
        copyfile(input_path, target)
        return [
            FrameRef(
                frame_id="frame_0001",
                timestamp=0.0,
                url=f"/static/tasks/{task_id}/frames/frame_0001.jpg",
            )
        ]

    # MVP placeholder: real video frame extraction can be added with OpenCV or ffmpeg.
    return []

