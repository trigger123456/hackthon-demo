import type { AnalyzeResponse } from "../types";

const API_BASE = import.meta.env.VITE_API_BASE ?? window.location.origin;

export type VisionConfigInput = {
  apiKey?: string;
  model?: string;
  apiBase?: string;
  enableOcr?: boolean;
};

export type AsrConfigInput = {
  apiKey?: string;
  model?: string;
  apiBase?: string;
  fileUrl?: string;
};

export async function analyzeFile(
  file: File,
  question: string,
  visionConfig: VisionConfigInput = {},
  asrConfig: AsrConfigInput = {},
): Promise<AnalyzeResponse> {
  const formData = new FormData();
  formData.append("file", file);
  formData.append("question", question);
  appendIfPresent(formData, "vision_api_key", visionConfig.apiKey);
  appendIfPresent(formData, "vision_model", visionConfig.model);
  appendIfPresent(formData, "vision_api_base", visionConfig.apiBase);
  appendIfPresent(formData, "asr_api_key", asrConfig.apiKey);
  appendIfPresent(formData, "asr_model", asrConfig.model);
  appendIfPresent(formData, "asr_api_base", asrConfig.apiBase);
  appendIfPresent(formData, "asr_file_url", asrConfig.fileUrl);
  formData.append("enable_ocr", String(Boolean(visionConfig.enableOcr)));

  const response = await fetch(`${API_BASE}/api/analyze`, {
    method: "POST",
    body: formData,
  });

  if (!response.ok) {
    throw new Error(`Analyze failed: ${response.status}`);
  }

  return response.json();
}

function appendIfPresent(formData: FormData, key: string, value?: string): void {
  const cleaned = value?.trim();
  if (cleaned) {
    formData.append(key, cleaned);
  }
}

export function assetUrl(path: string): string {
  if (path.startsWith("http")) return path;
  return `${API_BASE}${path}`;
}
