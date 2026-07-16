from pathlib import Path
from typing import Protocol
from uuid import uuid4

from app.core.config import settings


class ReadableUpload(Protocol):
    filename: str | None

    async def read(self) -> bytes:
        ...


def ensure_storage_dirs() -> None:
    settings.data_dir.mkdir(parents=True, exist_ok=True)
    uploads_dir().mkdir(parents=True, exist_ok=True)
    tasks_dir().mkdir(parents=True, exist_ok=True)


def uploads_dir() -> Path:
    return settings.data_dir / settings.uploads_dir_name


def tasks_dir() -> Path:
    return settings.data_dir / settings.tasks_dir_name


def create_task_dir(task_id: str) -> Path:
    path = tasks_dir() / task_id
    path.mkdir(parents=True, exist_ok=True)
    (path / "frames").mkdir(exist_ok=True)
    (path / "reports").mkdir(exist_ok=True)
    return path


def new_task_id() -> str:
    return f"task_{uuid4().hex[:10]}"


async def save_upload(file: ReadableUpload, task_id: str) -> Path:
    suffix = Path(file.filename or "upload.bin").suffix
    target = uploads_dir() / f"{task_id}{suffix}"
    content = await file.read()
    target.write_bytes(content)
    return target


def detect_input_type(path: Path) -> str:
    if path.suffix.lower() in {".mp4", ".mov", ".avi", ".mkv", ".webm"}:
        return "video"
    if path.suffix.lower() in {".mp3", ".m4a", ".wav"}:
        return "audio"
    if path.suffix.lower() in {".jpg", ".jpeg", ".png", ".bmp", ".webp"}:
        return "image"
    return "unknown"


def static_url(path: Path) -> str:
    relative = path.resolve().relative_to(settings.data_dir.resolve())
    return "/static/" + relative.as_posix()


def task_result_path(task_id: str) -> Path:
    return tasks_dir() / task_id / "result.json"
