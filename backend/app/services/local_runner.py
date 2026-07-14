from pathlib import Path

from app.services.pipeline import run_analysis_pipeline


class LocalUploadFile:
    def __init__(self, path: Path) -> None:
        self.path = path
        self.filename = path.name

    async def read(self) -> bytes:
        return self.path.read_bytes()


async def run_local_file(path: Path, question: str):
    if not path.exists():
        raise FileNotFoundError(path)

    return await run_analysis_pipeline(file=LocalUploadFile(path), question=question)
