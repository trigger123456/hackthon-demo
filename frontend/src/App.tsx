import { useEffect, useMemo, useRef, useState } from "react";
import type { DragEvent } from "react";
import { analyzeFile, assetUrl } from "./api/client";
import type { AgentResult, AnalyzeResponse, Evidence, ModuleTrace } from "./types";

const DEFAULT_QUESTION = "画面里有什么？现在正在发生什么？";

const MODULE_LABELS: Record<string, string> = {
  vision: "视觉",
  audio: "音频",
  ocr: "文字",
  fusion: "融合",
  qa: "问答",
  report: "报告",
};

export function App() {
  const [file, setFile] = useState<File | null>(null);
  const [question, setQuestion] = useState(DEFAULT_QUESTION);
  const [visionApiKey, setVisionApiKey] = useState("");
  const [visionModel, setVisionModel] = useState("");
  const [visionApiBase, setVisionApiBase] = useState("");
  const [enableOcr, setEnableOcr] = useState(false);
  const [result, setResult] = useState<AnalyzeResponse | null>(null);
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);
  const [dragActive, setDragActive] = useState(false);
  const fileInputRef = useRef<HTMLInputElement | null>(null);

  const previewUrl = useMemo(() => (file ? URL.createObjectURL(file) : ""), [file]);
  const fileKind = file?.type.startsWith("video") ? "video" : file?.type.startsWith("image") ? "image" : "unknown";

  useEffect(() => {
    return () => {
      if (previewUrl) URL.revokeObjectURL(previewUrl);
    };
  }, [previewUrl]);

  async function handleAnalyze() {
    if (!file) return;
    setLoading(true);
    setError("");
    try {
      const response = await analyzeFile(file, question, {
        apiKey: visionApiKey,
        model: visionModel,
        apiBase: visionApiBase,
        enableOcr,
      });
      setResult(response);
    } catch (err) {
      setError(err instanceof Error ? err.message : "分析失败");
    } finally {
      setLoading(false);
    }
  }

  function acceptFile(nextFile: File | null) {
    setFile(nextFile);
    setResult(null);
    setError("");
  }

  function handleDrop(event: DragEvent<HTMLDivElement>) {
    event.preventDefault();
    setDragActive(false);
    acceptFile(event.dataTransfer.files?.[0] ?? null);
  }

  return (
    <main className="appShell">
      <section className="workbench">
        <aside className="controlPane" aria-label="输入控制">
          <div className="brandBlock">
            <span className="eyebrow">SceneMind</span>
            <h1>多模态场景内容识别助手</h1>
            <p>上传图片或视频，系统会抽取视觉、音频和文字线索，并生成有依据的场景摘要。</p>
          </div>

          <div className="controlGroup">
            <div className="sectionTitle">
              <span>01</span>
              <h2>输入素材</h2>
            </div>
            <div
              className={dragActive ? "uploadBox isDragging" : "uploadBox"}
              onDragLeave={() => setDragActive(false)}
              onDragOver={(event) => {
                event.preventDefault();
                setDragActive(true);
              }}
              onDrop={handleDrop}
            >
              <input
                ref={fileInputRef}
                id="mediaFile"
                type="file"
                aria-label="选择媒体文件"
                accept="image/*,video/*"
                onChange={(event) => {
                  acceptFile(event.target.files?.[0] ?? null);
                }}
              />
              <strong>{file ? file.name : "选择图片或视频"}</strong>
              <small>{file ? formatFileSize(file.size) : "支持课堂、会议、实验室等场景素材"}</small>
              <div className="uploadActions">
                <button type="button" onClick={() => fileInputRef.current?.click()}>
                  浏览文件
                </button>
                {file && (
                  <button type="button" onClick={() => acceptFile(null)}>
                    清除
                  </button>
                )}
              </div>
            </div>
          </div>

          <div className="controlGroup">
            <div className="sectionTitle">
              <span>02</span>
              <h2>识别问题</h2>
            </div>
            <textarea
              aria-label="识别问题"
              value={question}
              onChange={(event) => setQuestion(event.target.value)}
              placeholder="例如：画面里有什么？音频里说了什么？屏幕上有哪些文字？"
            />
            <div className="promptChips">
              {["画面里有什么？", "他们在做什么？", "屏幕或黑板上有什么文字？"].map((item) => (
                <button key={item} type="button" onClick={() => setQuestion(item)}>
                  {item}
                </button>
              ))}
            </div>
          </div>

          <details className="modelSettings">
            <summary>模型配置</summary>
            <label htmlFor="visionModel">模型名称</label>
            <input
              id="visionModel"
              type="text"
              placeholder="例如 gpt-4o-mini 或你的视觉模型名"
              value={visionModel}
              onChange={(event) => setVisionModel(event.target.value)}
            />
            <label htmlFor="visionApiKey">API Key</label>
            <input
              id="visionApiKey"
              type="password"
              placeholder="不填写则使用后端配置"
              value={visionApiKey}
              onChange={(event) => setVisionApiKey(event.target.value)}
            />
            <label htmlFor="visionApiBase">API Base</label>
            <input
              id="visionApiBase"
              type="text"
              placeholder="默认 https://api.openai.com/v1"
              value={visionApiBase}
              onChange={(event) => setVisionApiBase(event.target.value)}
            />
            <label className="toggleRow" htmlFor="enableOcr">
              <input
                id="enableOcr"
                type="checkbox"
                checked={enableOcr}
                onChange={(event) => setEnableOcr(event.target.checked)}
              />
              <span>
                <strong>增强 OCR</strong>
                <small>尝试提取屏幕、黑板、PPT 或标牌中的可见文字。</small>
              </span>
            </label>
          </details>

          {error && <p className="errorText">{error}</p>}

          <button className="primaryButton" disabled={!file || loading} onClick={handleAnalyze}>
            {loading ? "分析中..." : "开始分析"}
          </button>
        </aside>

        <section className="stagePane" aria-label="场景建模结果">
          <div className="stageHeader">
            <div>
              <span className="eyebrow">Scene model</span>
              <h2>场景建模画布</h2>
            </div>
            <StatusPill loading={loading} result={result} />
          </div>

          <MetricBar file={file} loading={loading} result={result} />

          <div className="stageGrid">
            <div className={loading ? "mediaPanel isAnalyzing" : "mediaPanel"}>
              <div className="mediaViewport">
                {previewUrl && fileKind === "image" && <img src={previewUrl} alt="上传素材预览" />}
                {previewUrl && fileKind === "video" && <video src={previewUrl} controls />}
                {!previewUrl && (
                  <div className="emptyPreview">
                    <strong>等待素材</strong>
                    <span>上传后会在这里显示原始画面，并在下方生成关键帧。</span>
                  </div>
                )}
                {loading && (
                  <div className="analysisOverlay">
                    <span />
                    <strong>正在抽取多模态线索</strong>
                  </div>
                )}
              </div>
              <div className="mediaMeta">
                <span>{file ? fileKind.toUpperCase() : "MEDIA"}</span>
                <strong>{file?.name ?? "尚未选择文件"}</strong>
              </div>
            </div>

            <SceneGraph result={result} loading={loading} />
          </div>

          <div className="answerPanel">
            <div className="sectionTitle">
              <span>QA</span>
              <h2>自然语言回答</h2>
            </div>
            <p>{result?.answer ?? "完成分析后，这里会基于融合结果回答你的问题，并说明主要证据来源。"}</p>
          </div>

          {result && (
            <div className="resultGrid">
              <SummaryPanel result={result} />
              <FramesPanel result={result} />
              <AgentsPanel agents={result.agents} />
              <EvidencePanel evidence={result.evidence} />
              <TracePanel traces={result.traces} />
              <ReportPanel result={result} />
            </div>
          )}
        </section>
      </section>
    </main>
  );
}

function StatusPill({ loading, result }: { loading: boolean; result: AnalyzeResponse | null }) {
  if (loading) return <span className="statusPill running">运行中</span>;
  if (result) return <span className="statusPill done">已完成</span>;
  return <span className="statusPill idle">待分析</span>;
}

function MetricBar({ file, loading, result }: { file: File | null; loading: boolean; result: AnalyzeResponse | null }) {
  const metrics = [
    { label: "素材状态", value: file ? "已载入" : "待上传" },
    { label: "运行状态", value: loading ? "分析中" : result ? "已完成" : "待分析" },
    { label: "关键帧", value: result ? `${result.frames.length}` : "-" },
    { label: "证据数", value: result ? `${result.evidence.length}` : "-" },
    { label: "融合置信度", value: result ? `${Math.round(result.fusion.confidence * 100)}%` : "-" },
  ];

  return (
    <div className="metricBar" aria-label="分析指标">
      {metrics.map((metric) => (
        <div key={metric.label}>
          <span>{metric.label}</span>
          <strong>{metric.value}</strong>
        </div>
      ))}
    </div>
  );
}

function SceneGraph({ result, loading }: { result: AnalyzeResponse | null; loading: boolean }) {
  const nodes = [
    { id: "vision", label: "视觉", detail: result?.agents.find((item) => item.modality === "vision")?.summary },
    { id: "audio", label: "音频", detail: result?.agents.find((item) => item.modality === "audio")?.summary },
    { id: "ocr", label: "OCR", detail: result?.agents.find((item) => item.modality === "ocr")?.summary },
    { id: "fusion", label: "融合", detail: result?.fusion.global_summary },
  ];

  return (
    <div className="graphPanel">
      <div className="sectionTitle">
        <span>Flow</span>
        <h2>多模态链路</h2>
      </div>
      <div className={loading ? "graphNodes isRunning" : "graphNodes"}>
        {nodes.map((node, index) => (
          <article className="graphNode" key={node.id}>
            <span>{String(index + 1).padStart(2, "0")}</span>
            <strong>{node.label}</strong>
            <p>{node.detail || "等待模块输出"}</p>
          </article>
        ))}
      </div>
    </div>
  );
}

function SummaryPanel({ result }: { result: AnalyzeResponse }) {
  return (
    <article className="resultPanel summaryPanel">
      <div className="sectionTitle">
        <span>SUM</span>
        <h2>融合摘要</h2>
      </div>
      <p>{result.fusion.global_summary}</p>
      <div className="contentList">
        {result.fusion.content_items.map((item) => (
          <span key={item}>{item}</span>
        ))}
      </div>
    </article>
  );
}

function FramesPanel({ result }: { result: AnalyzeResponse }) {
  return (
    <article className="resultPanel framesPanel">
      <div className="sectionTitle">
        <span>FRM</span>
        <h2>关键帧</h2>
      </div>
      {result.frames.length > 0 ? (
        <div className="frameStrip">
          {result.frames.map((frame) => (
            <figure key={frame.frame_id}>
              <img src={assetUrl(frame.url)} alt={frame.frame_id} />
              <figcaption>{frame.timestamp.toFixed(1)}s</figcaption>
            </figure>
          ))}
        </div>
      ) : (
        <p className="mutedText">当前没有生成关键帧。</p>
      )}
    </article>
  );
}

function AgentsPanel({ agents }: { agents: AgentResult[] }) {
  return (
    <article className="resultPanel agentsPanel">
      <div className="sectionTitle">
        <span>MOD</span>
        <h2>模块结果</h2>
      </div>
      <div className="agentList">
        {agents.map((agent) => (
          <AgentCard agent={agent} key={agent.modality} />
        ))}
      </div>
    </article>
  );
}

function AgentCard({ agent }: { agent: AgentResult }) {
  return (
    <article className="agentCard">
      <div className="agentHeader">
        <strong>{MODULE_LABELS[agent.modality] ?? agent.modality}</strong>
        <span>{Math.round(agent.confidence * 100)}%</span>
      </div>
      <p>{agent.summary}</p>
      {agent.objects.length > 0 && <TagRow title="对象" items={agent.objects} />}
      {agent.actions.length > 0 && <TagRow title="动作" items={agent.actions} />}
      {agent.texts.length > 0 && <CopyableTextRow items={agent.texts} />}
      {agent.transcript && (
        <p className="transcript">
          <strong>转写：</strong>
          {agent.transcript}
        </p>
      )}
    </article>
  );
}

function EvidencePanel({ evidence }: { evidence: Evidence[] }) {
  return (
    <article className="resultPanel evidencePanel">
      <div className="sectionTitle">
        <span>EVD</span>
        <h2>证据列表</h2>
      </div>
      <ul className="evidenceList">
        {evidence.map((item, index) => (
          <li key={`${item.type}-${index}`}>
            <span>{item.type}</span>
            <p>{item.content}</p>
          </li>
        ))}
      </ul>
    </article>
  );
}

function TracePanel({ traces }: { traces: ModuleTrace[] }) {
  return (
    <article className="resultPanel tracePanel">
      <div className="sectionTitle">
        <span>RUN</span>
        <h2>执行链路</h2>
      </div>
      <ol className="traceList">
        {traces.map((trace) => (
          <li key={trace.name}>
            <span>{trace.name}</span>
            <strong>{trace.status}</strong>
            <em>{trace.elapsed_ms.toFixed(1)} ms</em>
          </li>
        ))}
      </ol>
    </article>
  );
}

function ReportPanel({ result }: { result: AnalyzeResponse }) {
  return (
    <article className="resultPanel reportPanel">
      <div className="sectionTitle">
        <span>RPT</span>
        <h2>任务与报告</h2>
      </div>
      <dl className="metaList">
        <div>
          <dt>任务 ID</dt>
          <dd>{result.task_id}</dd>
        </div>
        <div>
          <dt>输入类型</dt>
          <dd>{result.input_type}</dd>
        </div>
        <div>
          <dt>状态</dt>
          <dd>{result.task.status}</dd>
        </div>
      </dl>
      <div className="reportLinks">
        <a href={assetUrl(result.report.markdown_url)} target="_blank" rel="noreferrer">
          Markdown 报告
        </a>
        <a href={assetUrl(result.report.json_url)} target="_blank" rel="noreferrer">
          JSON 结果
        </a>
      </div>
    </article>
  );
}

function CopyableTextRow({ items }: { items: string[] }) {
  const [copied, setCopied] = useState("");

  async function copyText(value: string, label: string) {
    await navigator.clipboard.writeText(value);
    setCopied(label);
    window.setTimeout(() => setCopied(""), 1400);
  }

  return (
    <div className="tagRow copyableTextRow">
      <span>文字</span>
      <div>
        <button className="copyAllButton" type="button" onClick={() => copyText(items.join("\n"), "all")}>
          {copied === "all" ? "已复制全部" : "复制全部"}
        </button>
        {items.map((item, index) => (
          <button
            className="copyChip"
            key={`${item}-${index}`}
            type="button"
            title="点击复制这段文字"
            onClick={() => copyText(item, String(index))}
          >
            {item}
            {copied === String(index) && <em>已复制</em>}
          </button>
        ))}
      </div>
    </div>
  );
}

function TagRow({ title, items }: { title: string; items: string[] }) {
  return (
    <div className="tagRow">
      <span>{title}</span>
      <div>
        {items.map((item) => (
          <b key={item}>{item}</b>
        ))}
      </div>
    </div>
  );
}

function formatFileSize(size: number) {
  if (size < 1024 * 1024) return `${(size / 1024).toFixed(1)} KB`;
  return `${(size / 1024 / 1024).toFixed(1)} MB`;
}
