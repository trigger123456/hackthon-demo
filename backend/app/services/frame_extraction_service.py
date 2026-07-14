from pathlib import Path
from shutil import copyfile

from app.core.config import settings
from app.core.schemas import FrameRef
from app.core.storage import static_url


def extract_frames(task_id: str, input_path: Path, input_type: str) -> list[FrameRef]:
    frame_dir = settings.data_dir / settings.tasks_dir_name / task_id / "frames"

    if input_type == "image":
        suffix = input_path.suffix if input_path.suffix.lower() in {".jpg", ".jpeg", ".png", ".bmp", ".webp"} else ".jpg"
        target = frame_dir / f"frame_0001{suffix}"
        copyfile(input_path, target)
        return [
            FrameRef(
                frame_id="frame_0001",
                timestamp=0.0,
                url=static_url(target),
                path=str(target),
            )
        ]

    if input_type == "video":
        return _extract_video_frames_with_optional_cv2(task_id=task_id, input_path=input_path, frame_dir=frame_dir)

    return []


def _extract_video_frames_with_optional_cv2(task_id: str, input_path: Path, frame_dir: Path) -> list[FrameRef]:
    try:
        import cv2  # type: ignore
    except ImportError:
        return []

    capture = cv2.VideoCapture(str(input_path))
    if not capture.isOpened():
        return []

    frame_count = int(capture.get(cv2.CAP_PROP_FRAME_COUNT) or 0)
    fps = float(capture.get(cv2.CAP_PROP_FPS) or 0.0)
    if frame_count <= 0:
        capture.release()
        return []

    sample_count = min(5, frame_count)
    indexes = sorted({round(i * (frame_count - 1) / max(sample_count - 1, 1)) for i in range(sample_count)})
    frames: list[FrameRef] = []

    for order, frame_index in enumerate(indexes, start=1):
        capture.set(cv2.CAP_PROP_POS_FRAMES, frame_index)
        ok, frame = capture.read()
        if not ok:
            continue

        target = frame_dir / f"frame_{order:04d}.jpg"
        cv2.imwrite(str(target), frame)
        timestamp = frame_index / fps if fps > 0 else float(order - 1)
        frames.append(
            FrameRef(
                frame_id=f"frame_{order:04d}",
                timestamp=round(timestamp, 2),
                url=static_url(target),
                path=str(target),
            )
        )

    capture.release()
    return frames
