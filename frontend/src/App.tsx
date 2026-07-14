import { useState } from "react";
import { analyzeFile, assetUrl } from "./api/client";
import type { AnalyzeResponse } from "./types";

export function App() {
  const [file, setFile] = useState<File | null>(null);
  const [question, setQuestion] = useState("画面里有什么？现在正在发生什么？");
  const [result, setResult] = useState<AnalyzeResponse | null>(null);
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  async function handleAnalyze() {
    if (!file) return;
    setLoading(true);
    setError("");
    try {
      setResult(await analyzeFile(file, question));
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
          <p>多模态场景内容识别助手</p>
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
            onChange={(event) => setFile(event.target.files?.[0] ?? null)}
          />
          <textarea value={question} onChange={(event) => setQuestion(event.target.value)} />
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
            <div className="frames">
              {result.frames.map((frame) => (
                <figure key={frame.frame_id}>
                  <img src={assetUrl(frame.url)} alt={frame.frame_id} />
                  <figcaption>{frame.timestamp.toFixed(1)}s</figcaption>
                </figure>
              ))}
            </div>
          </div>

          <div className="panel">
            <h2>模块结果</h2>
            {result.agents.map((agent) => (
              <article className="agent" key={agent.modality}>
                <strong>{agent.modality}</strong>
                <p>{agent.summary}</p>
              </article>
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
        </section>
      )}
    </main>
  );
}

