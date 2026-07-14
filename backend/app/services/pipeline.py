from fastapi import UploadFile

from app.core.schemas import AnalyzeResponse
from app.core.storage import create_task_dir, detect_input_type, new_task_id, save_upload
from app.services.audio_agent import analyze_audio
from app.services.frame_extraction_service import extract_frames
from app.services.fusion_agent import fuse_agent_results
from app.services.ocr_agent import analyze_ocr
from app.services.qa_agent import answer_question
from app.services.vision_agent import analyze_vision


async def run_analysis_pipeline(file: UploadFile, question: str) -> AnalyzeResponse:
    task_id = new_task_id()
    task_dir = create_task_dir(task_id)
    upload_path = await save_upload(file, task_id)
    input_type = detect_input_type(upload_path)

    frames = extract_frames(task_id=task_id, input_path=upload_path, input_type=input_type)
    vision_result = analyze_vision(task_id=task_id, frames=frames, input_path=upload_path)
    audio_result = analyze_audio(task_id=task_id, input_path=upload_path, input_type=input_type)
    ocr_result = analyze_ocr(task_id=task_id, frames=frames)

    agents = [vision_result, audio_result, ocr_result]
    fusion = fuse_agent_results(task_id=task_id, agent_results=agents)
    answer = answer_question(question=question, fusion=fusion, agent_results=agents)
    evidence = [item for result in agents for item in result.evidence]

    return AnalyzeResponse(
        task_id=task_id,
        input_type=input_type,
        question=question,
        answer=answer,
        fusion=fusion,
        agents=agents,
        evidence=evidence,
        frames=frames,
    )

