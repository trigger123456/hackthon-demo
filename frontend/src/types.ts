export type Evidence = {
  type: string;
  content: string;
  source?: string;
  confidence?: number;
  timestamp?: number;
};

export type FrameRef = {
  frame_id: string;
  timestamp: number;
  url: string;
  path?: string;
};

export type AgentResult = {
  modality: string;
  summary: string;
  scene_type?: string;
  objects: string[];
  actions: string[];
  texts: string[];
  transcript: string;
  evidence: Evidence[];
  confidence: number;
  metadata?: Record<string, unknown>;
};

export type TaskInfo = {
  task_id: string;
  status: string;
  input_type: string;
  filename: string;
  file_url?: string;
  created_at: string;
};

export type ModuleTrace = {
  name: string;
  status: string;
  elapsed_ms: number;
  message?: string;
};

export type ReportRef = {
  markdown_url: string;
  json_url: string;
};

export type ActivitySuggestion = {
  activity_type: string;
  current_activity: string;
  suggestions: string[];
  rationale: string[];
  confidence: number;
};

export type AnalyzeResponse = {
  task: TaskInfo;
  task_id: string;
  input_type: string;
  question: string;
  answer: string;
  fusion: {
    task_id: string;
    scene_type: string;
    global_summary: string;
    content_items: string[];
    confidence: number;
  };
  suggestion: ActivitySuggestion;
  agents: AgentResult[];
  evidence: Evidence[];
  frames: FrameRef[];
  report: ReportRef;
  traces: ModuleTrace[];
};
