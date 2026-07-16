from pydantic import BaseModel, Field


class TaskInfo(BaseModel):
    task_id: str
    status: str
    input_type: str
    filename: str
    file_url: str | None = None
    created_at: str


class Evidence(BaseModel):
    type: str
    content: str
    source: str | None = None
    confidence: float | None = None
    timestamp: float | None = None


class FrameRef(BaseModel):
    frame_id: str
    timestamp: float
    url: str
    path: str | None = None


class AgentResult(BaseModel):
    modality: str
    summary: str
    scene_type: str | None = None
    objects: list[str] = Field(default_factory=list)
    actions: list[str] = Field(default_factory=list)
    texts: list[str] = Field(default_factory=list)
    transcript: str = ""
    events: list[dict] = Field(default_factory=list)
    evidence: list[Evidence] = Field(default_factory=list)
    confidence: float = 0.0
    metadata: dict = Field(default_factory=dict)


class ModuleTrace(BaseModel):
    name: str
    status: str
    elapsed_ms: float
    message: str = ""


class FusionResult(BaseModel):
    task_id: str
    scene_type: str
    global_summary: str
    content_items: list[str] = Field(default_factory=list)
    timeline: list[dict] = Field(default_factory=list)
    confidence: float = 0.0


class ActivitySuggestion(BaseModel):
    activity_type: str = "unknown"
    current_activity: str = "当前画面内容不足，暂时无法判断正在进行的具体事情。"
    suggestions: list[str] = Field(default_factory=list)
    rationale: list[str] = Field(default_factory=list)
    confidence: float = 0.0


class ReportRef(BaseModel):
    markdown_url: str
    json_url: str


class AnalyzeResponse(BaseModel):
    task: TaskInfo
    task_id: str
    input_type: str
    question: str
    answer: str
    fusion: FusionResult
    suggestion: ActivitySuggestion = Field(default_factory=ActivitySuggestion)
    agents: list[AgentResult]
    evidence: list[Evidence]
    frames: list[FrameRef]
    report: ReportRef
    traces: list[ModuleTrace] = Field(default_factory=list)
