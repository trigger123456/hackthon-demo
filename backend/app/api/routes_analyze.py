from fastapi import APIRouter, File, Form, UploadFile

from app.core.schemas import AnalyzeResponse
from app.services.pipeline import run_analysis_pipeline


router = APIRouter()


@router.post("/analyze", response_model=AnalyzeResponse)
async def analyze(
    file: UploadFile = File(...),
    question: str = Form("画面里有什么？现在正在发生什么？"),
) -> AnalyzeResponse:
    return await run_analysis_pipeline(file=file, question=question)

