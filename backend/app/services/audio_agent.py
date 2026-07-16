import csv
import math
import os
import struct
import subprocess
import time
import wave
import json
import urllib.error
import urllib.request
import uuid
from pathlib import Path

from app.core.config import settings
from app.core.ffmpeg import find_ffmpeg
from app.core.schemas import AgentResult, Evidence
from app.core.storage import static_url


def analyze_audio(
    task_id: str,
    input_path: Path,
    input_type: str,
    asr_api_key: str | None = None,
    asr_model: str | None = None,
    asr_api_base: str | None = None,
    asr_file_url: str | None = None,
) -> AgentResult:
    if input_type == "image":
        return AgentResult(
            modality="audio",
            summary="图片输入没有音频内容。",
            evidence=[],
            confidence=1.0,
            metadata={"task_id": task_id, "mode": "skipped"},
        )

    if input_type not in {"video", "audio"}:
        return AgentResult(
            modality="audio",
            summary="当前输入类型不包含可分析音频。",
            evidence=[],
            confidence=1.0,
            metadata={"task_id": task_id, "mode": "unsupported_input"},
        )

    audio_dir = settings.data_dir / settings.tasks_dir_name / task_id / "audio"
    audio_dir.mkdir(parents=True, exist_ok=True)
    wav_path = audio_dir / "audio.wav"

    extraction = _extract_audio_with_ffmpeg(input_path=input_path, wav_path=wav_path)
    if not extraction.ok:
        return AgentResult(
            modality="audio",
            summary=extraction.summary,
            events=[],
            evidence=[
                Evidence(
                    type="audio",
                    content=extraction.summary,
                    source=str(input_path),
                    confidence=0.25,
                )
            ],
            confidence=0.25,
            metadata={"task_id": task_id, "mode": extraction.mode, "detail": extraction.detail},
        )

    profile = _profile_wav(wav_path)
    asr_result = _transcribe_with_dashscope_asr(
        wav_path=wav_path,
        api_key=asr_api_key,
        model=asr_model,
        api_base=asr_api_base,
        file_url=asr_file_url,
    )
    local_transcript = "" if asr_result.text else _transcribe_with_optional_faster_whisper(wav_path)
    transcript = asr_result.text or local_transcript
    events = _build_audio_events(profile)

    voice_text = "检测到较明显的人声或讲解声" if profile["speech_like_ratio"] >= 0.18 else "未检测到明显连续人声"
    if transcript:
        transcript_text = "，并生成了语音转写"
    elif asr_result.error:
        transcript_text = "；ASR 转写未成功，已保留基础音频检测"
    else:
        transcript_text = "；当前未配置 ASR 或 Whisper 转写"
    source_text = "音频文件" if input_type == "audio" else "视频中提取音频"
    summary = (
        f"已分析{source_text}，时长约 {profile['duration_seconds']:.1f}s，"
        f"平均音量 {profile['rms_percent']:.1f}%，{voice_text}{transcript_text}。"
    )

    evidence = [
        Evidence(
            type="audio",
            content=(
                f"{source_text}已转换为标准 WAV：时长 {profile['duration_seconds']:.1f}s，"
                f"峰值音量 {profile['peak_percent']:.1f}%，有声片段占比 {profile['speech_like_ratio'] * 100:.1f}%"
            ),
            source=static_url(wav_path),
            confidence=0.72,
        )
    ]
    if transcript:
        evidence.append(
            Evidence(
                type="audio_transcript",
                content=transcript,
                source=static_url(wav_path),
                confidence=0.78,
            )
        )

    return AgentResult(
        modality="audio",
        summary=summary,
        transcript=transcript,
        events=events,
        evidence=evidence,
        confidence=0.72 if not transcript else 0.82,
        metadata={
            "task_id": task_id,
            "mode": "basic_audio_profile" if not transcript else "basic_audio_profile_with_transcript",
            "audio_url": static_url(wav_path),
            "asr_mode": asr_result.mode,
            "asr_model": asr_result.model,
            "audio_asr_error": asr_result.error,
            "local_transcription_mode": "faster_whisper" if local_transcript else "",
            **profile,
        },
    )


class _TranscriptionResult:
    def __init__(self, text: str = "", mode: str = "asr_not_configured", model: str = "", error: str = "") -> None:
        self.text = text
        self.mode = mode
        self.model = model
        self.error = error


class _ExtractionResult:
    def __init__(self, ok: bool, mode: str, summary: str, detail: str = "") -> None:
        self.ok = ok
        self.mode = mode
        self.summary = summary
        self.detail = detail


def _extract_audio_with_ffmpeg(input_path: Path, wav_path: Path) -> _ExtractionResult:
    ffmpeg_path = find_ffmpeg()
    if ffmpeg_path is None:
        return _ExtractionResult(
            ok=False,
            mode="tool_missing",
            summary="音频分析需要本机安装 ffmpeg；当前未检测到 ffmpeg，因此无法提取或转换音频。",
        )

    command = [
        ffmpeg_path,
        "-y",
        "-i",
        str(input_path),
        "-vn",
        "-ac",
        "1",
        "-ar",
        "16000",
        "-sample_fmt",
        "s16",
        str(wav_path),
    ]
    completed = subprocess.run(command, capture_output=True, text=True)
    if completed.returncode != 0 or not wav_path.exists() or wav_path.stat().st_size == 0:
        detail = (completed.stderr or completed.stdout or "").strip()[-600:]
        return _ExtractionResult(
            ok=False,
            mode="extract_failed",
            summary="未能提取或转换可分析音频；文件可能没有音轨，或 ffmpeg 无法解析该格式。",
            detail=detail,
        )

    return _ExtractionResult(ok=True, mode="extracted", summary="音频提取成功。")


def _profile_wav(wav_path: Path) -> dict:
    with wave.open(str(wav_path), "rb") as reader:
        channels = reader.getnchannels()
        sample_width = reader.getsampwidth()
        framerate = reader.getframerate()
        frame_count = reader.getnframes()
        raw = reader.readframes(frame_count)

    samples = _decode_pcm(raw=raw, sample_width=sample_width, channels=channels)
    if not samples or framerate <= 0:
        return {
            "duration_seconds": 0.0,
            "rms_percent": 0.0,
            "peak_percent": 0.0,
            "speech_like_ratio": 0.0,
            "sample_rate": framerate,
        }

    duration_seconds = len(samples) / framerate
    rms = math.sqrt(sum(sample * sample for sample in samples) / len(samples))
    peak = max(abs(sample) for sample in samples)
    speech_like_ratio = _estimate_speech_like_ratio(samples=samples, sample_rate=framerate)

    return {
        "duration_seconds": round(duration_seconds, 2),
        "rms_percent": round(rms * 100, 2),
        "peak_percent": round(peak * 100, 2),
        "speech_like_ratio": round(speech_like_ratio, 3),
        "sample_rate": framerate,
    }


def _decode_pcm(raw: bytes, sample_width: int, channels: int) -> list[float]:
    if not raw:
        return []

    if sample_width == 2:
        count = len(raw) // 2
        values = struct.unpack("<" + "h" * count, raw[: count * 2])
        scale = 32768.0
    elif sample_width == 1:
        values = tuple(byte - 128 for byte in raw)
        scale = 128.0
    elif sample_width == 4:
        count = len(raw) // 4
        values = struct.unpack("<" + "i" * count, raw[: count * 4])
        scale = 2147483648.0
    else:
        return []

    if channels <= 1:
        return [max(-1.0, min(1.0, value / scale)) for value in values]

    mono: list[float] = []
    for index in range(0, len(values) - channels + 1, channels):
        mono.append(sum(values[index : index + channels]) / channels / scale)
    return [max(-1.0, min(1.0, value)) for value in mono]


def _estimate_speech_like_ratio(samples: list[float], sample_rate: int) -> float:
    window_size = max(int(sample_rate * 0.5), 1)
    if len(samples) < window_size:
        window_size = len(samples)

    rms_values: list[float] = []
    for start in range(0, len(samples), window_size):
        window = samples[start : start + window_size]
        if not window:
            continue
        rms_values.append(math.sqrt(sum(sample * sample for sample in window) / len(window)))

    if not rms_values:
        return 0.0

    sorted_rms = sorted(rms_values)
    floor_index = min(len(sorted_rms) - 1, max(0, int(len(sorted_rms) * 0.2)))
    noise_floor = sorted_rms[floor_index]
    threshold = max(0.015, min(noise_floor * 2.8, 0.04))
    active_windows = sum(1 for value in rms_values if value >= threshold)
    return active_windows / len(rms_values)


def _build_audio_events(profile: dict) -> list[dict]:
    duration = profile["duration_seconds"]
    if duration <= 0:
        return []

    if profile["speech_like_ratio"] >= 0.18:
        return [
            {
                "type": "speech_like_audio",
                "description": "检测到一段或多段较明显的人声/讲解声特征",
                "start": 0.0,
                "end": duration,
                "confidence": 0.68,
            }
        ]

    if profile["rms_percent"] < 0.8:
        return [
            {
                "type": "quiet_audio",
                "description": "音频整体较安静，未检测到明显连续人声",
                "start": 0.0,
                "end": duration,
                "confidence": 0.62,
            }
        ]

    return [
        {
            "type": "background_audio",
            "description": "检测到背景声或非连续声音，但未形成明显讲解声判断",
            "start": 0.0,
            "end": duration,
            "confidence": 0.58,
        }
    ]


def _transcribe_with_dashscope_asr(
    wav_path: Path,
    api_key: str | None = None,
    model: str | None = None,
    api_base: str | None = None,
    file_url: str | None = None,
) -> _TranscriptionResult:
    resolved_api_key = _first_present(
        api_key,
        os.getenv("SCENEMIND_ASR_API_KEY"),
        os.getenv("DASHSCOPE_API_KEY"),
        _load_dashscope_api_key_from_csv(),
    )
    resolved_model = _first_present(model, os.getenv("SCENEMIND_ASR_MODEL"), "qwen3-asr-flash")
    resolved_api_base = _first_present(
        api_base,
        os.getenv("SCENEMIND_ASR_API_BASE"),
        "https://dashscope.aliyuncs.com/compatible-mode/v1",
    )
    native_only_models = ("fun-asr", "paraformer")
    resolved_file_url = _first_present(file_url, os.getenv("SCENEMIND_ASR_FILE_URL"))
    use_native_asr = bool(resolved_file_url) or any(name in resolved_model.lower() for name in native_only_models)

    if use_native_asr:
        return _transcribe_with_dashscope_native_asr(
            api_key=resolved_api_key,
            model=resolved_model,
            file_url=resolved_file_url,
        )

    if any(name in resolved_model.lower() for name in native_only_models):
        return _TranscriptionResult(
            mode="dashscope_native_asr_required",
            model=resolved_model,
            error=(
                f"{resolved_model} 通常走 DashScope 原生 ASR 异步接口，不是 OpenAI-compatible "
                "/audio/transcriptions。原生接口一般需要公网可访问的音频 URL 或 OSS 文件；"
                "当前本地直传模式请先使用 qwen3-asr-flash，或改造为 OSS 上传后再调用原生 ASR。"
            ),
        )

    if not resolved_api_key:
        return _TranscriptionResult(mode="asr_not_configured", model=resolved_model)

    endpoint = f"{resolved_api_base.rstrip('/')}/audio/transcriptions"
    try:
        body, content_type = _build_multipart_body(
            fields={"model": resolved_model},
            file_field="file",
            file_name=wav_path.name,
            file_content=wav_path.read_bytes(),
            file_content_type="audio/wav",
        )
        request = urllib.request.Request(
            endpoint,
            data=body,
            method="POST",
            headers={
                "Authorization": f"Bearer {resolved_api_key}",
                "Content-Type": content_type,
                "Accept": "application/json",
            },
        )
        with urllib.request.urlopen(request, timeout=120) as response:
            payload = response.read().decode("utf-8", errors="replace")
    except urllib.error.HTTPError as exc:
        detail = exc.read().decode("utf-8", errors="replace").strip()[-500:]
        hint = ""
        if exc.code == 404:
            hint = "；该 ASR 兼容接口路径可能未开放，请改用 DashScope 原生 ASR 或本地 Whisper"
        return _TranscriptionResult(
            mode="dashscope_asr_failed",
            model=resolved_model,
            error=f"ASR HTTP {exc.code}: {detail or exc.reason}{hint}",
        )
    except (urllib.error.URLError, TimeoutError, OSError) as exc:
        return _TranscriptionResult(
            mode="dashscope_asr_failed",
            model=resolved_model,
            error=(
                f"ASR 请求失败：{exc}。如果错误是 10054，通常表示远端关闭了当前请求；"
                "常见原因是 ASR 接口路径或模型类型不匹配。"
            ),
        )

    try:
        data = json.loads(payload)
    except json.JSONDecodeError:
        return _TranscriptionResult(
            mode="dashscope_asr_failed",
            model=resolved_model,
            error="ASR 返回了非 JSON 内容",
        )

    text = _extract_transcript_text(data)
    if not text:
        return _TranscriptionResult(
            mode="dashscope_asr_failed",
            model=resolved_model,
            error="ASR 返回成功，但没有解析到 text 字段",
        )

    return _TranscriptionResult(text=text, mode="dashscope_asr", model=resolved_model)


def _transcribe_with_dashscope_native_asr(api_key: str, model: str, file_url: str) -> _TranscriptionResult:
    if not api_key:
        return _TranscriptionResult(mode="dashscope_native_asr_not_configured", model=model)

    if not file_url:
        return _TranscriptionResult(
            mode="dashscope_native_asr_required",
            model=model,
            error=(
                f"{model} 需要 DashScope 原生 ASR 异步接口，并且必须提供公网可访问的音频 URL "
                "或 OSS URL。请在前端“公网音频 URL / OSS URL”中填写文件地址，或使用本地 faster-whisper。"
            ),
        )

    endpoint = _first_present(
        os.getenv("SCENEMIND_ASR_NATIVE_ENDPOINT"),
        "https://dashscope.aliyuncs.com/api/v1/services/audio/asr/transcription",
    )
    try:
        submission = _dashscope_native_submit(endpoint=endpoint, api_key=api_key, model=model, file_url=file_url)
    except urllib.error.HTTPError as exc:
        detail = exc.read().decode("utf-8", errors="replace").strip()[-600:]
        return _TranscriptionResult(
            mode="dashscope_native_asr_failed",
            model=model,
            error=f"DashScope 原生 ASR 提交失败 HTTP {exc.code}: {detail or exc.reason}",
        )
    except (urllib.error.URLError, TimeoutError, OSError) as exc:
        return _TranscriptionResult(
            mode="dashscope_native_asr_failed",
            model=model,
            error=f"DashScope 原生 ASR 请求失败：{exc}",
        )

    task_id = _extract_task_id(submission)
    if not task_id:
        return _TranscriptionResult(
            mode="dashscope_native_asr_failed",
            model=model,
            error="DashScope 原生 ASR 已返回，但没有解析到 task_id。",
        )

    try:
        poll_result = _poll_dashscope_task(api_key=api_key, task_id=task_id)
    except urllib.error.HTTPError as exc:
        detail = exc.read().decode("utf-8", errors="replace").strip()[-600:]
        return _TranscriptionResult(
            mode="dashscope_native_asr_failed",
            model=model,
            error=f"DashScope 原生 ASR 轮询失败 HTTP {exc.code}: {detail or exc.reason}",
        )
    except (urllib.error.URLError, TimeoutError, OSError) as exc:
        return _TranscriptionResult(
            mode="dashscope_native_asr_failed",
            model=model,
            error=f"DashScope 原生 ASR 轮询请求失败：{exc}",
        )
    text = _extract_transcript_text(poll_result)
    if text:
        return _TranscriptionResult(text=text, mode="dashscope_native_asr", model=model)

    output = poll_result.get("output") if isinstance(poll_result.get("output"), dict) else {}
    task_status = output.get("task_status") or poll_result.get("task_status") or "UNKNOWN"
    return _TranscriptionResult(
        mode="dashscope_native_asr_failed",
        model=model,
        error=f"DashScope 原生 ASR 任务 {task_id} 未解析到转写文本，状态：{task_status}。",
    )


def _dashscope_native_submit(endpoint: str, api_key: str, model: str, file_url: str) -> dict:
    payload = {
        "model": model,
        "input": {"file_urls": [file_url]},
        "parameters": {},
    }
    request = urllib.request.Request(
        endpoint,
        data=json.dumps(payload).encode("utf-8"),
        method="POST",
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
            "X-DashScope-Async": "enable",
        },
    )
    with urllib.request.urlopen(request, timeout=60) as response:
        return json.loads(response.read().decode("utf-8", errors="replace"))


def _poll_dashscope_task(api_key: str, task_id: str) -> dict:
    endpoint_template = _first_present(
        os.getenv("SCENEMIND_ASR_TASK_ENDPOINT_TEMPLATE"),
        "https://dashscope.aliyuncs.com/api/v1/tasks/{task_id}",
    )
    timeout_seconds = float(_first_present(os.getenv("SCENEMIND_ASR_POLL_TIMEOUT_SECONDS"), "60"))
    interval_seconds = float(_first_present(os.getenv("SCENEMIND_ASR_POLL_INTERVAL_SECONDS"), "2"))
    deadline = time.monotonic() + timeout_seconds
    last_result: dict = {}

    while time.monotonic() <= deadline:
        request = urllib.request.Request(
            endpoint_template.format(task_id=task_id),
            method="GET",
            headers={"Authorization": f"Bearer {api_key}"},
        )
        with urllib.request.urlopen(request, timeout=30) as response:
            last_result = json.loads(response.read().decode("utf-8", errors="replace"))

        output = last_result.get("output") if isinstance(last_result.get("output"), dict) else {}
        status = output.get("task_status") or last_result.get("task_status")
        if status in {"SUCCEEDED", "FAILED", "CANCELED", "UNKNOWN"}:
            return _hydrate_native_transcription_result(last_result)
        time.sleep(interval_seconds)

    output = last_result.setdefault("output", {})
    if isinstance(output, dict):
        output["task_status"] = output.get("task_status") or "TIMEOUT"
    return last_result


def _hydrate_native_transcription_result(data: dict) -> dict:
    urls = _collect_transcription_urls(data)
    for url in urls:
        try:
            with urllib.request.urlopen(url, timeout=60) as response:
                payload = json.loads(response.read().decode("utf-8", errors="replace"))
        except (urllib.error.URLError, TimeoutError, OSError, json.JSONDecodeError):
            continue
        text = _extract_transcript_text(payload)
        if text:
            output = data.setdefault("output", {})
            if isinstance(output, dict):
                output["transcript"] = text
            return data
    return data


def _extract_task_id(data: dict) -> str:
    output = data.get("output") if isinstance(data.get("output"), dict) else {}
    value = output.get("task_id") or data.get("task_id")
    return value if isinstance(value, str) else ""


def _collect_transcription_urls(data: dict) -> list[str]:
    urls: list[str] = []

    def visit(value) -> None:
        if isinstance(value, dict):
            for key, nested in value.items():
                if isinstance(nested, str) and "url" in key.lower() and nested.startswith("http"):
                    urls.append(nested)
                else:
                    visit(nested)
        elif isinstance(value, list):
            for nested in value:
                visit(nested)

    visit(data)
    return urls


def _first_present(*values: str | None) -> str:
    for value in values:
        cleaned = value.strip() if value else ""
        if cleaned:
            return cleaned
    return ""


def _load_dashscope_api_key_from_csv() -> str:
    csv_path = os.getenv("SCENEMIND_DASHSCOPE_KEY_CSV", "").strip()
    if not csv_path:
        return ""

    path = Path(csv_path)
    if not path.exists():
        return ""

    try:
        with path.open("r", encoding="utf-8-sig", newline="") as handle:
            rows = list(csv.DictReader(handle))
    except (OSError, csv.Error, UnicodeDecodeError):
        return ""

    for row in rows:
        if row.get("id") != "apiKey":
            continue
        for key, value in row.items():
            if key != "id" and isinstance(value, str) and value.strip().startswith("sk-"):
                return value.strip()
    return ""


def _build_multipart_body(
    fields: dict[str, str],
    file_field: str,
    file_name: str,
    file_content: bytes,
    file_content_type: str,
) -> tuple[bytes, str]:
    boundary = f"scenemind-{uuid.uuid4().hex}"
    parts: list[bytes] = []

    for name, value in fields.items():
        parts.extend(
            [
                f"--{boundary}\r\n".encode("utf-8"),
                f'Content-Disposition: form-data; name="{name}"\r\n\r\n'.encode("utf-8"),
                value.encode("utf-8"),
                b"\r\n",
            ]
        )

    parts.extend(
        [
            f"--{boundary}\r\n".encode("utf-8"),
            f'Content-Disposition: form-data; name="{file_field}"; filename="{file_name}"\r\n'.encode("utf-8"),
            f"Content-Type: {file_content_type}\r\n\r\n".encode("utf-8"),
            file_content,
            b"\r\n",
            f"--{boundary}--\r\n".encode("utf-8"),
        ]
    )
    return b"".join(parts), f"multipart/form-data; boundary={boundary}"


def _extract_transcript_text(data: dict) -> str:
    candidates = [
        data.get("text"),
        data.get("transcript"),
        data.get("output", {}).get("text") if isinstance(data.get("output"), dict) else None,
        data.get("output", {}).get("transcript") if isinstance(data.get("output"), dict) else None,
    ]
    for candidate in candidates:
        if isinstance(candidate, str) and candidate.strip():
            return candidate.strip()

    nested_texts = _collect_text_values(data)
    if nested_texts:
        return " ".join(nested_texts)

    choices = data.get("choices")
    if isinstance(choices, list) and choices:
        first = choices[0]
        if isinstance(first, dict):
            message = first.get("message")
            if isinstance(message, dict) and isinstance(message.get("content"), str):
                return message["content"].strip()
    return ""


def _collect_text_values(data: dict) -> list[str]:
    texts: list[str] = []
    text_keys = {"text", "transcript", "sentence", "begin_time_text"}

    def visit(value, key: str = "") -> None:
        if isinstance(value, dict):
            for nested_key, nested_value in value.items():
                visit(nested_value, nested_key)
        elif isinstance(value, list):
            for nested_value in value:
                visit(nested_value, key)
        elif isinstance(value, str):
            normalized_key = key.lower()
            if normalized_key in text_keys and value.strip():
                texts.append(value.strip())

    output = data.get("output") if isinstance(data.get("output"), dict) else data
    visit(output)

    deduped: list[str] = []
    for text in texts:
        if text not in deduped:
            deduped.append(text)
    return deduped


def _transcribe_with_optional_faster_whisper(wav_path: Path) -> str:
    if os.getenv("SCENEMIND_ENABLE_WHISPER", "").lower() not in {"1", "true", "yes"}:
        return ""

    try:
        from faster_whisper import WhisperModel  # type: ignore
    except ImportError:
        return ""

    model_name = os.getenv("SCENEMIND_WHISPER_MODEL", "base")
    device = os.getenv("SCENEMIND_WHISPER_DEVICE", "cpu")
    compute_type = os.getenv("SCENEMIND_WHISPER_COMPUTE_TYPE", "int8")
    language = os.getenv("SCENEMIND_WHISPER_LANGUAGE", "").strip() or None
    model = WhisperModel(model_name, device=device, compute_type=compute_type)
    segments, _ = model.transcribe(str(wav_path), vad_filter=True, language=language)
    texts = [segment.text.strip() for segment in segments if segment.text.strip()]
    return " ".join(texts)
