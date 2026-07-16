import os
from pathlib import Path
from shutil import which

from app.core.config import settings


def find_ffmpeg() -> str | None:
    configured_path = os.getenv("SCENEMIND_FFMPEG_PATH")
    if configured_path and Path(configured_path).exists():
        return configured_path

    local_path = settings.project_root / ".tools" / "ffmpeg" / "bin" / "ffmpeg.exe"
    if local_path.exists():
        return str(local_path)

    system_path = which("ffmpeg")
    if system_path:
        return system_path

    try:
        import imageio_ffmpeg  # type: ignore
    except ImportError:
        return None

    ffmpeg_path = imageio_ffmpeg.get_ffmpeg_exe()
    if ffmpeg_path and Path(ffmpeg_path).exists():
        return ffmpeg_path

    return None
