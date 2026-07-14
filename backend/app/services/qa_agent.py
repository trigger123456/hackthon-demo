from app.core.schemas import AgentResult, FusionResult


def answer_question(question: str, fusion: FusionResult, agent_results: list[AgentResult]) -> str:
    if "异常" in question or "风险" in question:
        return (
            "当前版本主要做内容识别，还不输出异常判断或风险等级。"
            f"从已识别内容看：{fusion.global_summary}"
        )

    evidence_text = "；".join(result.summary for result in agent_results if result.summary)
    return f"{fusion.global_summary}。主要依据包括：{evidence_text}"

