from pathlib import Path
from pydantic import BaseModel


class Settings(BaseModel):
    app_name: str = "SceneMind API"
    data_dir: Path = Path(__file__).resolve().parents[2] / "data"
    uploads_dir_name: str = "uploads"
    tasks_dir_name: str = "tasks"
    cors_origins: list[str] = ["http://localhost:5173", "http://127.0.0.1:5173"]


settings = Settings()

