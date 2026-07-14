# 交接给另一个 Codex 使用者

## 交接方式

最推荐使用 GitHub 或 Gitee：

1. 你把当前项目推到远程仓库。
2. 队友 clone 仓库到本地。
3. 队友用 Codex 打开项目根目录。
4. 队友把下面的“接手提示词”发给 Codex。

如果来不及建仓库，也可以直接压缩整个 `hackthon-demo` 文件夹发给队友。注意不要包含 `.venv/`、`node_modules/`、运行时上传文件和大视频素材。

## 队友本地环境

需要：

- Python 3.11+
- Node.js 20+
- Git
- 可选：ffmpeg
- 可选：OpenCV / Whisper / PaddleOCR，第一阶段 mock 跑通不需要

后端启动：

```bash
cd backend
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

前端启动：

```bash
cd frontend
npm install
npm run dev
```

## 接手提示词

队友打开 Codex 后，可以直接发送：

```text
请先阅读 AGENTS.md、README.md、docs/architecture.md、docs/collaboration.md。

这是 SceneMind：多模态场景内容识别助手。当前 MVP 只做内容识别，不做异常判断和风险等级。

请重点理解：
1. 后端 FastAPI 的 /api/analyze 接口。
2. backend/app/services/ 下的 Vision、Audio、OCR、Fusion、QA 模块。
3. 前端 React/Vite 的上传、结果展示和证据列表。
4. 所有模块通过 JSON 输入输出协作，不能互相读取内部变量。

我现在负责：<填写你的任务>
你需要帮我负责：<填写队友任务>

请先给出你对当前项目结构的理解，然后开始实现你负责的部分。
```

## 双人任务拆分建议

### 你负责前端

让队友负责后端：

```text
我负责 frontend/src 下的页面、上传、结果展示和 Demo 包装。
你负责 backend/app 下的接口、pipeline、Vision/Audio/OCR/Fusion/QA 模块。
请先保持 /api/analyze 返回结构不变，逐步把 mock agent 替换为真实能力。
```

### 你负责后端

让队友负责前端：

```text
我负责 backend/app 下的接口、pipeline 和 AI 模块。
你负责 frontend/src 下的上传页面、关键帧展示、模块结果展示、证据列表和样式。
请只依赖 /api/analyze 返回的 JSON，不要依赖后端内部文件结构。
```

## 协作规则

- 每次改接口字段，必须同步更新 `backend/app/core/schemas.py` 和 `frontend/src/types.ts`。
- 后端可以先 mock，前端不能等真实模型才开始做。
- 前端只调用 API，不直接读取后端文件。
- 后端替换模型时尽量不改 API 字段名。
- 每个人只改自己负责的目录，跨目录修改前先沟通。
- 每天或每个阶段结束前，把能跑的版本提交一次。

## 推荐 Git 流程

```bash
git init
git add .
git commit -m "Initialize SceneMind MVP scaffold"
git branch -M main
git remote add origin <你的仓库地址>
git push -u origin main
```

队友：

```bash
git clone <你的仓库地址>
cd hackthon-demo
```

协作分支建议：

```bash
git checkout -b feat/frontend-demo
git checkout -b feat/backend-pipeline
```

## 交接时必须说明的边界

当前第一阶段只做：

- 图片/视频上传。
- 视频关键帧占位或抽帧。
- 视觉内容摘要。
- 音频内容摘要。
- OCR 文本摘要。
- 多模态融合摘要。
- 内容识别问答。

当前第一阶段不做：

- 异常判断。
- 风险等级。
- 学生注意力分析。
- 安全责任判断。
- 复杂音频事件分类。
- 实时摄像头流。

