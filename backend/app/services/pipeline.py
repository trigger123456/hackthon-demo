import json
import time
from datetime import datetime, timezone

from app.core.schemas import AnalyzeResponse, ModuleTrace, TaskInfo
from app.core.storage import ReadableUpload, create_task_dir, detect_input_type, ensure_storage_dirs, new_task_id, save_upload, static_url, task_result_path
from app.services.audio_agent import analyze_audio
from app.services.context_suggestion_agent import generate_activity_suggestion
from app.services.frame_extraction_service import extract_frames
from app.services.fusion_agent import fuse_agent_results
from app.services.ocr_agent import analyze_ocr
from app.services.qa_agent import answer_question
from app.services.report_agent import generate_report
from app.services.vision_agent import analyze_vision


async def run_analysis_pipeline(
    file: ReadableUpload,
    question: str,
    vision_api_key: str | None = None,
    vision_model: str | None = None,
    vision_api_base: str | None = None,
    asr_api_key: str | None = None,
    asr_model: str | None = None,
    asr_api_base: str | None = None,
    asr_file_url: str | None = None,
    enable_ocr: bool = False,
) -> AnalyzeResponse:
    ensure_storage_dirs()
    task_id = new_task_id()
    create_task_dir(task_id)
    upload_path = await save_upload(file, task_id)
    input_type = detect_input_type(upload_path)
    task = TaskInfo(
        task_id=task_id,
        status="completed",
        input_type=input_type,
        filename=file.filename or upload_path.name,
        file_url=static_url(upload_path),
        created_at=datetime.now(timezone.utc).isoformat(),
    )
    traces: list[ModuleTrace] = []

    frames = _trace(traces, "frame_extraction", lambda: extract_frames(task_id=task_id, input_path=upload_path, input_type=input_type))
    vision_result = _trace(
        traces,
        "vision_agent",
        lambda: analyze_vision(
            task_id=task_id,
            frames=frames,
            input_path=upload_path,
            api_key=vision_api_key,
            model=vision_model,
            api_base=vision_api_base,
        ),
    )
    audio_result = _trace(
        traces,
        "audio_agent",
        lambda: analyze_audio(
            task_id=task_id,
            input_path=upload_path,
            input_type=input_type,
            asr_api_key=asr_api_key,
            asr_model=asr_model,
            asr_api_base=asr_api_base,
            asr_file_url=asr_file_url,
        ),
    )
    ocr_result = _trace(
        traces,
        "ocr_agent",
        lambda: analyze_ocr(
            task_id=task_id,
            frames=frames,
            enabled=enable_ocr,
            api_key=vision_api_key,
            model=vision_model,
            api_base=vision_api_base,
        ),
    )

    agents = [vision_result, audio_result, ocr_result]
    fusion = _trace(traces, "fusion_agent", lambda: fuse_agent_results(task_id=task_id, agent_results=agents))
    suggestion = _trace(traces, "suggestion_agent", lambda: generate_activity_suggestion(fusion=fusion, agent_results=agents))
    answer = _trace(traces, "qa_agent", lambda: answer_question(question=question, fusion=fusion, agent_results=agents))
    evidence = [item for result in agents for item in result.evidence]
    report = _trace(
        traces,
        "report_agent",
        lambda: generate_report(
            task_id=task_id,
            question=question,
            answer=answer,
            fusion=fusion,
            suggestion=suggestion,
            agent_results=agents,
            evidence=evidence,
            frames=frames,
        ),
    )

    response = AnalyzeResponse(
        task=task,
        task_id=task_id,
        input_type=input_type,
        question=question,
        answer=answer,
        fusion=fusion,
        suggestion=suggestion,
        agents=agents,
        evidence=evidence,
        frames=frames,
        report=report,
        traces=traces,
    )
    task_result_path(task_id).write_text(response.model_dump_json(indent=2), encoding="utf-8")
    return response


def load_task_result(task_id: str) -> AnalyzeResponse:
    path = task_result_path(task_id)
    data = json.loads(path.read_text(encoding="utf-8"))
    return AnalyzeResponse.model_validate(data)


def _trace(traces: list[ModuleTrace], name: str, fn):
    started = time.perf_counter()
    try:
        result = fn()
    except Exception as exc:
        elapsed = (time.perf_counter() - started) * 1000
        traces.append(ModuleTrace(name=name, status="failed", elapsed_ms=round(elapsed, 2), message=str(exc)))
        raise

    elapsed = (time.perf_counter() - started) * 1000
    traces.append(ModuleTrace(name=name, status="ok", elapsed_ms=round(elapsed, 2)))
    return result
