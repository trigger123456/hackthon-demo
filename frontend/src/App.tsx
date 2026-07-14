import { useState } from "react";
import { analyzeFile, assetUrl } from "./api/client";
import type { AgentResult, AnalyzeResponse } from "./types";

export function App() {
  const [file, setFile] = useState<File | null>(null);
  const [question, setQuestion] = useState("画面里有什么？现在正在发生什么？");
  const [visionApiKey, setVisionApiKey] = useState("");
  const [visionModel, setVisionModel] = useState("");
  const [visionApiBase, setVisionApiBase] = useState("");
  const [result, setResult] = useState<AnalyzeResponse | null>(null);
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  async function handleAnalyze() {
    if (!file) return;
    setLoading(true);
    setError("");
    try {
      setResult(
        await analyzeFile(file, question, {
          apiKey: visionApiKey,
          model: visionModel,
          apiBase: visionApiBase,
        }),
      );
    } catch (err) {
      setError(err instanceof Error ? err.message : "分析失败");
    } finally {
      setLoading(false);
    }
  }

  return (
    <main className="shell">
      <section className="toolbar">
        <div>
          <h1>SceneMind</h1>
          <p>多模态场景内容识别助手，本地模块化 Demo 框架</p>
        </div>
        <button disabled={!file || loading} onClick={handleAnalyze}>
          {loading ? "分析中..." : "开始分析"}
        </button>
      </section>

      <section className="workspace">
        <div className="panel">
          <h2>输入</h2>
          <input
            type="file"
            accept="image/*,video/*"
            onChange={(event) => {
              setFile(event.target.files?.[0] ?? null);
              setResult(null);
              setError("");
            }}
          />
          <label htmlFor="question">问题</label>
          <textarea value={question} onChange={(event) => setQuestion(event.target.value)} />

          <div className="configBox">
            <h3>视觉模型配置（可选）</h3>
            <p className="hint">
              填写后本次分析会临时调用该视觉模型；不填写则使用后端预留配置，若后端也未配置则走本地预检。
            </p>
            <label htmlFor="visionModel">模型名</label>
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
              placeholder="不填写则使用后端预留配置"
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
          </div>

          {file && <p className="hint">已选择：{file.name}</p>}
          {error && <p className="error">{error}</p>}
        </div>

        <div className="panel">
          <h2>回答</h2>
          <p>{result?.answer ?? "上传图片或视频后，这里会显示内容识别回答。"}</p>
        </div>
      </section>

      {result && (
        <section className="results">
          <div className="panel overview">
            <h2>任务信息</h2>
            <div className="metaGrid">
              <span>任务 ID</span>
              <strong>{result.task_id}</strong>
              <span>输入类型</span>
              <strong>{result.input_type}</strong>
              <span>文件名</span>
              <strong>{result.task.filename}</strong>
              <span>状态</span>
              <strong>{result.task.status}</strong>
            </div>
            <div className="links">
              <a href={assetUrl(result.report.markdown_url)} target="_blank" rel="noreferrer">
                查看 Markdown 报告
              </a>
              <a href={assetUrl(result.report.json_url)} target="_blank" rel="noreferrer">
                查看 JSON 结果
              </a>
            </div>
          </div>

          <div className="panel">
            <h2>融合摘要</h2>
            <p>{result.fusion.global_summary}</p>
            <ul>
              {result.fusion.content_items.map((item) => (
                <li key={item}>{item}</li>
              ))}
            </ul>
          </div>

          <div className="panel">
            <h2>关键帧</h2>
            {result.frames.length > 0 ? (
              <div className="frames">
                {result.frames.map((frame) => (
                  <figure key={frame.frame_id}>
                    <img src={assetUrl(frame.url)} alt={frame.frame_id} />
                    <figcaption>{frame.timestamp.toFixed(1)}s</figcaption>
                  </figure>
                ))}
              </div>
            ) : (
              <p className="hint">当前没有生成关键帧。视频抽帧需要安装 OpenCV 或 ffmpeg。</p>
            )}
          </div>

          <div className="panel">
            <h2>模块结果</h2>
            {result.agents.map((agent) => (
              <AgentCard agent={agent} key={agent.modality} />
            ))}
          </div>

          <div className="panel">
            <h2>证据</h2>
            <ul>
              {result.evidence.map((item, index) => (
                <li key={`${item.type}-${index}`}>
                  [{item.type}] {item.content}
                </li>
              ))}
            </ul>
          </div>

          <div className="panel">
            <h2>执行链路</h2>
            <ol className="traceList">
              {result.traces.map((trace) => (
                <li key={trace.name}>
                  <span>{trace.name}</span>
                  <strong>{trace.status}</strong>
                  <em>{trace.elapsed_ms.toFixed(1)} ms</em>
                </li>
              ))}
            </ol>
          </div>
        </section>
      )}
    </main>
  );
}

function AgentCard({ agent }: { agent: AgentResult }) {
  return (
    <article className="agent">
      <div className="agentHeader">
        <strong>{agent.modality}</strong>
        <span>{Math.round(agent.confidence * 100)}%</span>
      </div>
      <p>{agent.summary}</p>
      {agent.objects.length > 0 && <TagRow title="物体/人物" items={agent.objects} />}
      {agent.actions.length > 0 && <TagRow title="动作" items={agent.actions} />}
      {agent.texts.length > 0 && <TagRow title="文字" items={agent.texts} />}
      {agent.transcript && (
        <p className="transcript">
          <strong>转写：</strong>
          {agent.transcript}
        </p>
      )}
    </article>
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
