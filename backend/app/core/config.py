from pathlib import Path
from pydantic import BaseModel


class Settings(BaseModel):
    app_name: str = "SceneMind API"
    project_root: Path = Path(__file__).resolve().parents[3]
    data_dir: Path = Path(__file__).resolve().parents[3] / "runtime"
    frontend_dist_dir: Path = Path(__file__).resolve().parents[3] / "runtime" / "frontend-web"
    uploads_dir_name: str = "uploads"
    tasks_dir_name: str = "tasks"
    cors_origins: list[str] = ["http://localhost:5173", "http://127.0.0.1:5173"]
    cors_origin_regex: str = r"http://(localhost|127\.0\.0\.1):\d+"


settings = Settings()
