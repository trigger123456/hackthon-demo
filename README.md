# SceneMind

当前版本：`v2.1`

多模态场景内容识别助手。第一阶段目标是完成一个稳定的内容识别闭环：

```text
上传图片/视频/音频 -> 抽帧/音频/OCR -> 视觉/声音/文字摘要 -> 融合摘要 -> 自然语言问答
```

MVP 不做异常判断、风险等级、主动澄清和复杂行为分析，主要回答“画面里有什么、人在做什么、听到了什么、识别到了哪些文字”，并基于识别结果给出下一步建议。

## 先看：Demo 模式和模型配置

这个 Demo 必须先讲清楚运行模式：

- 没有配置真实视觉模型时，后端只做本地图片预检，不会假装识别出具体人物、物体或动作。
- 配置 `SCENEMIND_VISION_API_KEY` 和 `SCENEMIND_VISION_MODEL` 后，后端会调用 OpenAI-compatible 视觉模型做图片内容识别，并复用同一模型提取画面文字。
- 也可以在前端“视觉模型配置（可选）”里临时输入模型名、API Key 和 API Base；不填写则使用后端预留配置。
- 音频转写有独立的“音频转写配置”，不要把 `qwen3-asr-flash`、`fun-asr-mtl`、`paraformer` 这类 ASR 模型填到“视觉/OCR 模型配置”里。
- 前端提供“增强文字识别（OCR）”开关。打开后会额外提取图片、屏幕、黑板或 PPT 中的可见文字；关闭时不额外调用 OCR。
- 当前项目没有写死某一个大模型，实际调用哪个模型由环境变量决定。

详细说明见：[docs/demo-modes-and-model-config.md](docs/demo-modes-and-model-config.md)。

## 技术栈

- Backend: Python 3.11+、FastAPI、Pydantic、Pillow
- Frontend: Node.js 20+、React、Vite、TypeScript
- AI modules: Vision 和 OCR 可复用 OpenAI-compatible 视觉模型；Audio 可用 ffmpeg 提取音频并做基础声音检测，也可选接入 faster-whisper 转写；视频抽帧可用 OpenCV 或 ffmpeg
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

### 推荐启动方式

开发时双击或运行：

```cmd
start-dev.bat
```

它会自动打开两个终端：

- 后端：`http://localhost:8010`
- 前端：`http://localhost:5173`

适合日常开发，因为前端 Vite 会热更新，后端 Uvicorn 会在 Python 文件变化后自动 reload。

答辩或交付时运行：

```cmd
build-and-serve.bat
```

它会先执行前端构建，再由 FastAPI 托管 `runtime/frontend-web`，最终只需要打开一个地址：

```text
http://localhost:8010
```

也就是说，成熟交付模式下用户不需要知道前端和后端是分开的，只访问后端服务提供的页面。

如果脚本提示缺少依赖，先按下面“后端”和“前端”的首次安装步骤配置环境。

### 后端

第一次运行时，需要先创建虚拟环境并安装后端依赖：

```cmd
cd /d E:\Projects\hackthon-demo\backend
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

`pip install -r requirements.txt` 的作用是安装后端需要的 Python 包，例如 FastAPI、Uvicorn、Pydantic、Pillow。一般只需要在第一次配置环境时运行一次；之后如果 `requirements.txt` 没有变化，就不需要每次启动都安装。

视频和音频增强能力依赖本机可选工具：

- 视频抽帧：优先使用 OpenCV；如果没有 OpenCV，会尝试调用系统里的 `ffmpeg`。
- 音频分析：需要系统能直接运行 `ffmpeg`，用于从视频或独立音频文件里提取/转换 `audio.wav`。
- 语音转写：默认推荐使用本地 `faster-whisper`，启动脚本会设置 `SCENEMIND_ENABLE_WHISPER=1` 并使用 `base` 模型做中文转写。

如果没有安装这些可选工具，系统仍会完成上传、任务记录、报告和其他模块流程，但视频关键帧或音频证据会返回明确的“工具缺失/能力未启用”说明。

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

### `Failed to fetch` 排查

如果前端点击“开始分析”后提示 `Failed to fetch`，通常说明浏览器没有连上后端 API，不代表前端页面本身崩溃。

本项目后端推荐运行在 `8010` 端口，前端请求地址也必须指向同一个端口。刚才遇到的问题就是：

- 后端实际可用地址是 `http://localhost:8010`。
- 前端旧默认地址曾指向 `http://localhost:8000`。
- 浏览器把 `/api/analyze` 请求发到 8000，但 8000 没有可用后端服务，于是报 `Failed to fetch`。

快速检查：

```text
http://localhost:8010/health
```

如果返回：

```json
{"status":"ok"}
```

说明后端正在运行。然后确认前端启动时使用了同一个 API 地址：

```cmd
cd /d E:\Projects\hackthon-demo\frontend
set VITE_API_BASE=http://localhost:8010
npm run dev
```

如果改过 `frontend/src/api/client.ts` 或 `VITE_API_BASE`，需要重启前端开发服务，让 Vite 重新读取配置。也可以在浏览器开发者工具的 Network 面板里查看 `/api/analyze` 实际请求到了哪个端口。

## 当前能力边界

当前本地框架已经具备：

- 图片上传后保存任务文件。
- 图片关键帧复制和静态文件访问。
- 视频输入会尝试抽取关键帧；有 OpenCV 时优先使用 OpenCV，没有 OpenCV 时尝试使用 ffmpeg 兜底。
- 视频音频和独立音频文件会尝试通过 ffmpeg 提取/转换为 WAV，并输出时长、平均音量、峰值音量和有声片段占比。
- Vision / Audio / OCR / Fusion / QA / Report 模块化流水线。
- Suggestion 模块会判断当前可能正在进行的事，并给出下一步建议；如果识别到论文/学术文档场景，会提供续写建议。
- JSON 结果和 Markdown 报告落盘。
- 前端展示任务信息、回答、融合摘要、关键帧、模块结果、证据和执行链路。

当前仍是框架版能力：

- Vision：配置视觉模型后可真实识别图片内容；未配置时只做本地图片预检。
- OCR：打开“增强文字识别（OCR）”并配置视觉模型后可提取画面文字；关闭时跳过，未配置模型时返回占位状态。
- Audio：支持视频内音频，也支持直接上传 `.mp3`、`.m4a`、`.wav`；安装 ffmpeg 后可进行基础音频检测；可选安装 faster-whisper 并设置 `SCENEMIND_ENABLE_WHISPER=1` 后生成语音转写。
- Suggestion：基于 Vision / OCR / Audio / Fusion 的结构化结果做规则化建议，不额外调用模型。
- 后续接专用模型时，可以替换 `backend/app/services/*_agent.py`。

### 视频与语音能力说明

视频和音频识别由两个部分组成：

1. **画面内容识别**：先从视频抽取关键帧，再把关键帧交给 Vision / OCR 模块分析。未配置真实视觉模型时，只会做本地图片预检，不会猜测具体人物、物体或动作。
2. **音频内容识别**：使用 ffmpeg 从视频或 `.mp3`、`.m4a`、`.wav` 文件中提取/转换单声道 16k WAV，基础模块会计算音频时长、音量、有声片段占比，并判断是否存在较明显的人声/讲解声特征。

本项目已经把 `faster-whisper` 写入 `backend/requirements.txt`。如果你是第一次配置环境，执行 `pip install -r requirements.txt` 后即可使用本地语音转写。手动启动后端时，建议设置：

```cmd
set SCENEMIND_ENABLE_WHISPER=1
set SCENEMIND_WHISPER_MODEL=base
set SCENEMIND_WHISPER_LANGUAGE=zh
set SCENEMIND_WHISPER_DEVICE=cpu
set SCENEMIND_WHISPER_COMPUTE_TYPE=int8
```

`base` 模型适合中文 Demo；如果机器性能较弱，可以换成 `tiny`，但中文短音频准确率会下降。第一次运行会从 Hugging Face 下载对应模型，之后会使用本机缓存。没有启用 Whisper 时，系统仍会返回基础音频检测结果，但 `transcript` 为空。

使用本地 Whisper 方案时，前端“音频转写配置”里的 ASR API Key 可以留空；留空后系统会跳过阿里云 ASR，直接使用本地 faster-whisper。若填写了阿里云 ASR Key，系统会先尝试云端 ASR，失败后再回退到本地 Whisper。

如果使用阿里云百炼 / DashScope 的免费 ASR 模型，推荐先用前端“音频转写配置”填写：

```text
ASR 模型名称: qwen3-asr-flash
ASR API Key: 你的阿里云百炼 / DashScope API Key
ASR API Base: https://dashscope.aliyuncs.com/compatible-mode/v1
```

也可以用后端环境变量配置：

```cmd
set SCENEMIND_ASR_API_KEY=你的阿里云百炼或DashScope API Key
set SCENEMIND_ASR_MODEL=qwen3-asr-flash
set SCENEMIND_ASR_API_BASE=https://dashscope.aliyuncs.com/compatible-mode/v1
```

注意：同一个阿里云 API Key 通常可以复用到多个已开通模型，但是否能调用成功取决于账号权限、免费额度、模型是否支持当前接口和 API Base 是否匹配。`fun-asr-mtl` 如果走的不是 OpenAI-compatible `/audio/transcriptions` 接口，可能需要单独接 DashScope 原生 ASR 适配；短音频 Demo 建议先用 `qwen3-asr-flash`。

如果要使用阿里云原生 ASR，例如 `fun-asr-mtl` 或 `paraformer-v2`，需要先把音频放到阿里云 OSS 或其他公网可访问地址，然后在前端“音频转写配置”填写：

```text
ASR 模型名称: fun-asr-mtl
ASR API Key: 可以留空；start-dev.bat 会从 D:\Downloads\默认业务空间-apiKey-6163382.csv 读取
公网音频 URL / OSS URL: https://your-bucket.oss-cn-hangzhou.aliyuncs.com/demo.m4a
```

如果你的 CSV 文件不在这个路径，可以在启动后端前手动设置：

```cmd
set SCENEMIND_DASHSCOPE_KEY_CSV=D:\Downloads\默认业务空间-apiKey-6163382.csv
```

这个 CSV 只提供 DashScope API Key，不能代替 OSS URL。也就是说：

```text
API Key: 从 CSV 自动读取
音频文件: 仍然需要先放到 OSS/公网地址，阿里云 ASR 才能访问
```

后端会走下面的原生异步链路：

```text
提交任务: https://dashscope.aliyuncs.com/api/v1/services/audio/asr/transcription
轮询结果: https://dashscope.aliyuncs.com/api/v1/tasks/{task_id}
```

当前项目已经支持“公网 URL 调用 + 轮询结果”。自动上传到 OSS 暂未默认启用，因为它还需要额外配置 OSS Bucket、Endpoint、AccessKey 或 STS Token。没有公网 URL 时，`fun-asr-mtl` 会返回明确提示，并回退到本地 `faster-whisper`。

如果页面提示：

```text
ASR 请求失败：<urlopen error [Errno 10054] 远程主机强迫关闭了一个现有的连接。>
```

优先按下面顺序处理：

1. 确认 `fun-asr-mtl`、`paraformer` 没有填在“视觉/OCR 模型配置”里。
2. “音频转写配置”里如果使用本地直传，先尝试 `qwen3-asr-flash` 和 `https://dashscope.aliyuncs.com/compatible-mode/v1`。
3. 如果仍失败，说明当前阿里云账号/模型很可能不支持 OpenAI-compatible `/audio/transcriptions` 这条路径。实测 DashScope 原生 ASR 路径 `https://dashscope.aliyuncs.com/api/v1/services/audio/asr/transcription` 是存在的，但它通常需要公网可访问的音频 URL 或 OSS 文件，不适合直接把本地 `localhost` 文件传给阿里云。
4. Demo 要快速跑通语音转写时，可以选择本地 `faster-whisper`；如果必须用 `fun-asr-mtl`，请先提供 OSS/公网音频 URL，再使用上面的原生 ASR 配置。

### 图片识别准确性说明

当前视觉模块已经去掉固定 mock 结果，不会再把任意图片都识别成“教室、学生、教师”。如果没有配置真实视觉模型，后端只会做本地图片预检，例如尺寸、亮度、主色调和边缘复杂度，并明确说明“不猜测具体人物、物体、场景或动作”。

如需启用真实图片内容识别和 OCR 文字提取，可以配置 OpenAI-compatible 视觉接口：

```cmd
set SCENEMIND_VISION_API_KEY=你的 API Key
set SCENEMIND_VISION_MODEL=你的视觉模型名
set SCENEMIND_VISION_API_BASE=https://api.openai.com/v1
```

其中 `SCENEMIND_VISION_API_BASE` 可省略，默认使用 `https://api.openai.com/v1`；如果使用本地或其他兼容服务，可以改成对应的 `/v1` 地址。
