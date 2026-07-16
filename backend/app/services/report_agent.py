import json
from pathlib import Path

from app.core.config import settings
from app.core.schemas import ActivitySuggestion, AgentResult, Evidence, FusionResult, FrameRef, ReportRef
from app.core.storage import static_url


def generate_report(
    task_id: str,
    question: str,
    answer: str,
    fusion: FusionResult,
    suggestion: ActivitySuggestion,
    agent_results: list[AgentResult],
    evidence: list[Evidence],
    frames: list[FrameRef],
) -> ReportRef:
    report_dir = settings.data_dir / settings.tasks_dir_name / task_id / "reports"
    report_dir.mkdir(parents=True, exist_ok=True)
    markdown_path = report_dir / "report.md"
    json_path = report_dir / "report.json"

    payload = {
        "task_id": task_id,
        "question": question,
        "answer": answer,
        "fusion": fusion.model_dump(),
        "suggestion": suggestion.model_dump(),
        "agents": [item.model_dump() for item in agent_results],
        "evidence": [item.model_dump() for item in evidence],
        "frames": [item.model_dump() for item in frames],
    }
    json_path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    markdown_path.write_text(_render_markdown(payload), encoding="utf-8")

    return ReportRef(markdown_url=static_url(markdown_path), json_url=static_url(json_path))


def _render_markdown(payload: dict) -> str:
    lines = [
        "# SceneMind 内容识别报告",
        "",
        f"- 任务 ID：`{payload['task_id']}`",
        f"- 用户问题：{payload['question']}",
        "",
        "## 回答",
        "",
        payload["answer"],
        "",
        "## 融合摘要",
        "",
        payload["fusion"]["global_summary"],
        "",
        "## 正在进行的事与建议",
        "",
        f"- 类型：`{payload['suggestion']['activity_type']}`",
        f"- 判断：{payload['suggestion']['current_activity']}",
        "",
        "### 下一步建议",
        "",
    ]

    for item in payload["suggestion"].get("suggestions", []):
        lines.append(f"- {item}")

    lines.extend([
        "",
        "## 内容项",
        "",
    ])

    for item in payload["fusion"].get("content_items", []):
        lines.append(f"- {item}")

    lines.extend(["", "## 模块结果", ""])
    for agent in payload["agents"]:
        lines.append(f"### {agent['modality']}")
        lines.append("")
        lines.append(agent["summary"])
        lines.append("")

    lines.extend(["## 证据", ""])
    for item in payload["evidence"]:
        source = f" 来源：{item.get('source')}" if item.get("source") else ""
        lines.append(f"- [{item['type']}] {item['content']}{source}")

    return "\n".join(lines) + "\n"
