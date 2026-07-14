# SceneMind

多模态场景内容识别助手。第一阶段目标是完成一个稳定的内容识别闭环：

```text
上传图片/视频 -> 抽帧/音频/OCR -> 视觉/声音/文字摘要 -> 融合摘要 -> 自然语言问答
```

MVP 不做异常判断、风险等级、主动澄清和复杂行为分析，只回答“画面里有什么、人在做什么、听到了什么、识别到了哪些文字”。

## 技术栈

- Backend: Python 3.11+、FastAPI、Pydantic
- Frontend: Node.js 20+、React、Vite、TypeScript
- AI modules: 先用 mock agent 跑通流程，后续替换为多模态模型、Whisper、PaddleOCR、OpenCV

## 目录结构

```text
backend/
  app/
    api/          # HTTP 路由
    core/         # 配置、Schema、存储
    services/     # 各个 agent 和 pipeline
frontend/
  src/
    api/          # 前端 API 调用
    components/   # 展示组件
    types.ts      # 与后端对齐的数据类型
docs/
  architecture.md
  collaboration.md
```

## 本地开发

### 后端

```bash
cd backend
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

接口文档：

```text
http://localhost:8000/docs
```

### 前端

```bash
cd frontend
npm install
npm run dev
```

前端默认地址：

```text
http://localhost:5173
```

## 双人开发建议

- A 同学负责前端和 Demo 展示：上传、预览、问答、证据列表、页面状态。
- B 同学负责后端和 AI 管线：文件接收、任务管理、Vision/Audio/OCR/Fusion/QA 模块。

两边只通过 `/api/analyze` 的 JSON 接口协作。后端先返回 mock 结果，前端先把页面跑通；后续逐步替换真实模型。

