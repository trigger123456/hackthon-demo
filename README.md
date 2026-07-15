# SceneMind

多模态场景内容识别助手。第一阶段目标是完成一个稳定的内容识别闭环：

```text
上传图片/视频 -> 抽帧/音频/OCR -> 视觉/声音/文字摘要 -> 融合摘要 -> 自然语言问答
```

MVP 不做异常判断、风险等级、主动澄清和复杂行为分析，只回答“画面里有什么、人在做什么、听到了什么、识别到了哪些文字”。

## 先看：Demo 模式和模型配置

这个 Demo 必须先讲清楚运行模式：

- 没有配置真实视觉模型时，后端只做本地图片预检，不会假装识别出具体人物、物体或动作。
- 配置 `SCENEMIND_VISION_API_KEY` 和 `SCENEMIND_VISION_MODEL` 后，后端会调用 OpenAI-compatible 视觉模型做图片内容识别，并复用同一模型提取画面文字。
- 也可以在前端“视觉模型配置（可选）”里临时输入模型名、API Key 和 API Base；不填写则使用后端预留配置。
- 前端提供“增强文字识别（OCR）”开关。打开后会额外提取图片、屏幕、黑板或 PPT 中的可见文字；关闭时不额外调用 OCR。
- 当前项目没有写死某一个大模型，实际调用哪个模型由环境变量决定。

详细说明见：[docs/demo-modes-and-model-config.md](docs/demo-modes-and-model-config.md)。

## 技术栈

- Backend: Python 3.11+、FastAPI、Pydantic、Pillow
- Frontend: Node.js 20+、React、Vite、TypeScript
- AI modules: Vision 和 OCR 可复用 OpenAI-compatible 视觉模型；Audio 先保留占位，后续可替换为 Whisper；视频抽帧可接 OpenCV
- Runtime: 上传文件、关键帧、报告和任务 JSON 默认写入项目根目录 `runtime/`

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
```

## 本地开发

以下命令按 Windows `cmd` 写法提供。项目分为后端和前端，需要分别启动两个窗口。

### 后端

第一次运行时，需要先创建虚拟环境并安装后端依赖：

```cmd
cd /d E:\Projects\hackthon-demo\backend
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

`pip install -r requirements.txt` 的作用是安装后端需要的 Python 包，例如 FastAPI、Uvicorn、Pydantic、Pillow。一般只需要在第一次配置环境时运行一次；之后如果 `requirements.txt` 没有变化，就不需要每次启动都安装。

日常启动后端：

```cmd
cd /d E:\Projects\hackthon-demo\backend
.venv\Scripts\activate
uvicorn app.main:app --reload --port 8010
```

健康检查：

```text
http://localhost:8010/health
```

接口文档：

```text
http://localhost:8010/docs
```

命令行本地分析：

```cmd
cd /d E:\Projects\hackthon-demo\backend
.venv\Scripts\activate
python -m app.cli E:\Projects\hackthon-demo\backend\data\demo-input.jpg --question "画面里有什么？"
```

### 前端

第一次运行时，需要安装前端依赖：

```cmd
cd /d E:\Projects\hackthon-demo\frontend
npm install
```

`npm install` 的作用是安装前端需要的 Node.js 包，例如 React、Vite、TypeScript。一般只需要第一次运行，或者 `package.json` 变化后再运行。

日常启动前端：

```cmd
cd /d E:\Projects\hackthon-demo\frontend
set VITE_API_BASE=http://localhost:8010
npm run dev
```

前端启动后，终端会显示实际访问地址，例如：

```text
http://localhost:5173
```

如果 5173 被占用，Vite 会自动换成 5174、5175 等端口。打开终端里显示的 `Local:` 地址即可。

## 当前能力边界

当前本地框架已经具备：

- 图片上传后保存任务文件。
- 图片关键帧复制和静态文件访问。
- 视频输入的接口占位；安装 OpenCV 后可抽取视频关键帧。
- Vision / Audio / OCR / Fusion / QA / Report 模块化流水线。
- JSON 结果和 Markdown 报告落盘。
- 前端展示任务信息、回答、融合摘要、关键帧、模块结果、证据和执行链路。

当前仍是框架版能力：

- Vision：配置视觉模型后可真实识别图片内容；未配置时只做本地图片预检。
- OCR：打开“增强文字识别（OCR）”并配置视觉模型后可提取画面文字；关闭时跳过，未配置模型时返回占位状态。
- Audio：当前仍是占位模块，后续可替换为 Whisper。
- 后续接专用模型时，可以替换 `backend/app/services/*_agent.py`。

### 图片识别准确性说明

当前视觉模块已经去掉固定 mock 结果，不会再把任意图片都识别成“教室、学生、教师”。如果没有配置真实视觉模型，后端只会做本地图片预检，例如尺寸、亮度、主色调和边缘复杂度，并明确说明“不猜测具体人物、物体、场景或动作”。

如需启用真实图片内容识别和 OCR 文字提取，可以配置 OpenAI-compatible 视觉接口：

```cmd
set SCENEMIND_VISION_API_KEY=你的 API Key
set SCENEMIND_VISION_MODEL=你的视觉模型名
set SCENEMIND_VISION_API_BASE=https://api.openai.com/v1
```

其中 `SCENEMIND_VISION_API_BASE` 可省略，默认使用 `https://api.openai.com/v1`；如果使用本地或其他兼容服务，可以改成对应的 `/v1` 地址。
