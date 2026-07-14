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
};

export type AnalyzeResponse = {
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
  agents: AgentResult[];
  evidence: Evidence[];
  frames: FrameRef[];
};

