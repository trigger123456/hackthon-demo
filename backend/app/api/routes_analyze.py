from fastapi import APIRouter, File, Form, HTTPException, UploadFile

from app.core.schemas import AnalyzeResponse
from app.services.pipeline import load_task_result, run_analysis_pipeline


router = APIRouter()


@router.post("/analyze", response_model=AnalyzeResponse)
async def analyze(
    file: UploadFile = File(...),
    question: str = Form("画面里有什么？现在正在发生什么？"),
    vision_api_key: str | None = Form(None),
    vision_model: str | None = Form(None),
    vision_api_base: str | None = Form(None),
    enable_ocr: bool = Form(False),
) -> AnalyzeResponse:
    return await run_analysis_pipeline(
        file=file,
        question=question,
        vision_api_key=vision_api_key,
        vision_model=vision_model,
        vision_api_base=vision_api_base,
        enable_ocr=enable_ocr,
    )


@router.get("/tasks/{task_id}", response_model=AnalyzeResponse)
def get_task(task_id: str) -> AnalyzeResponse:
    try:
        return load_task_result(task_id)
    except FileNotFoundError as exc:
        raise HTTPException(status_code=404, detail="Task not found") from exc
