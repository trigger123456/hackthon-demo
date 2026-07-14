from pydantic import BaseModel, Field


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


class FusionResult(BaseModel):
    task_id: str
    scene_type: str
    global_summary: str
    content_items: list[str] = Field(default_factory=list)
    timeline: list[dict] = Field(default_factory=list)
    confidence: float = 0.0


class AnalyzeResponse(BaseModel):
    task_id: str
    input_type: str
    question: str
    answer: str
    fusion: FusionResult
    agents: list[AgentResult]
    evidence: list[Evidence]
    frames: list[FrameRef]

