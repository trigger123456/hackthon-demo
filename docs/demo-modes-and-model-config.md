# Demo 模式与模型配置说明

这份说明必须在项目介绍和答辩前先讲清楚：SceneMind 第一阶段不是自研视觉模型，也不是默认就能真实识别所有图片内容。当前 Demo 支持“本地预检模式”和“真实视觉模型模式”两种运行方式。

## 1. 当前 Demo 为什么能用

当前后端已经有完整分析流水线：

```text
上传图片/视频
-> 保存任务文件
-> 抽取图片关键帧
-> Vision / Audio / OCR 模块分析
-> Fusion 合并摘要
-> QA 生成自然语言回答
-> 前端展示结果
```

所以即使没有配置真实大模型，Demo 也能跑通上传、分析、展示和问答流程。

但要注意：没有配置真实视觉模型时，系统不会假装识别出“学生、教师、教室”。它只做本地图片预检，例如：

- 图片尺寸
- 横向/竖向
- 亮度
- 主色调
- 边缘复杂度

这种模式只能说明图片基础质量，不能真正判断画面里有什么人、物体或动作。

## 2. 两种运行模式

### 2.1 本地预检模式

触发条件：

- 没有设置 `SCENEMIND_VISION_API_KEY`
- 或没有设置 `SCENEMIND_VISION_MODEL`

行为：

- 不调用外部大模型。
- 不需要 API Key。
- 不上传图片到第三方服务。
- 只返回图片基础信息。
- 明确提示“当前未配置真实视觉模型，因此不猜测具体人物、物体、场景或动作”。

适合用途：

- 演示系统流程。
- 测试前后端上传和展示。
- 没有网络、没有 Key、没有额度时保证项目能运行。

不适合用途：

- 真实图片内容识别。
- 判断画面里有哪些人、物体、动作。
- 答辩时声称系统已经完成真实视觉理解。

### 2.2 真实视觉模型模式

触发条件：

配置以下环境变量：

```cmd
set SCENEMIND_VISION_API_KEY=你的 API Key
set SCENEMIND_VISION_MODEL=你的视觉模型名
set SCENEMIND_VISION_API_BASE=https://api.openai.com/v1
```

其中 `SCENEMIND_VISION_API_BASE` 可以省略，默认是：

```text
https://api.openai.com/v1
```

行为：

- 后端把关键帧转成 base64 图片。
- 调用 OpenAI-compatible `/chat/completions` 接口。
- 要求视觉模型返回结构化 JSON。
- Vision Agent 返回场景摘要、场景类型、物体列表、动作列表、事件和置信度。
- OCR Agent 复用同一个视觉模型提取画面文字，返回文字列表、摘要和置信度。
- OCR 由前端“增强文字识别（OCR）”开关控制。关闭时不会额外调用 OCR；打开后才会提取画面文字。

适合用途：

- 真实图片内容识别。
- 展示“画面里有什么”“人在做什么”。
- 展示“屏幕或黑板上有什么文字”。
- 后续扩展专用 OCR、音频和问答融合。

需要注意：

- 部署者必须配置 API Key。
- 模型服务需要有可用额度。
- 网络需要能访问对应模型服务。
- 图片会发送给模型服务商，涉及隐私时要提前说明。
- 不同模型返回质量可能不一致，所以代码中要求模型尽量返回固定 JSON。

## 3. 当前调用的是什么大模型

当前项目没有写死某一个大模型。

实际调用哪个模型，优先取决于前端本次分析表单里的临时配置；如果前端没有填写，再使用后端运行环境里的配置：

```cmd
set SCENEMIND_VISION_MODEL=你的视觉模型名
```

例如可以配置为支持图片输入的 OpenAI-compatible 模型。项目代码只要求服务兼容 `/chat/completions` 接口，并支持 `image_url` 输入。

如果没有配置模型名和 Key，就不会调用大模型，而是自动回退到本地预检模式。

## 4. 前端临时输入 API Key

前端输入区有“视觉模型配置（可选）”：

- 模型名：本次分析要调用的视觉模型。
- API Key：本次分析临时使用的 Key。
- API Base：兼容 OpenAI `/v1` 格式的服务地址；不填则后端默认使用 `https://api.openai.com/v1`。
- 增强文字识别（OCR）：打开后提取图片、屏幕、黑板或 PPT 中的可见文字；关闭时只做视觉内容识别。

使用规则：

- 三项都不填：使用后端预留环境变量。
- 前端填写模型名和 API Key：本次请求优先使用前端填写的配置。
- OCR 开关关闭：不执行 OCR Agent 的模型调用。
- OCR 开关打开：复用同一视觉模型配置提取画面文字。
- 后端不会把 API Key 写入任务 JSON、报告或前端结果。
- API Key 会随本次 HTTP 请求发送到后端，所以只建议在本地 Demo 或可信部署环境使用。

## 5. 别的用户使用时会不会有障碍

普通访问网页的用户：

- 如果项目已经由团队部署好，并且后端配置了模型 Key，普通用户不需要自己配置。
- 用户只需要上传图片或视频并输入问题。
- 如果部署者允许，也可以让用户在前端临时填写自己的模型 Key。

部署者或开发者：

- 需要安装后端依赖。
- 需要启动 FastAPI 后端。
- 需要启动前端。
- 如果要真实识别图片，需要配置视觉模型 API Key 和模型名。

可能的障碍：

- 没有 API Key。
- API Key 没有额度。
- 网络访问不了模型服务。
- 模型不支持图片输入。
- 上传图片太大或格式不支持。
- 隐私场景不允许把图片传到云端模型。

## 6. 答辩时建议怎么说

可以这样说明：

> 当前 Demo 第一阶段重点是跑通多模态内容识别流程。系统支持无 Key 的本地预检模式，用于保证上传、任务管理、结果展示和问答链路稳定；也预留了真实视觉大模型接口。配置 `SCENEMIND_VISION_API_KEY` 和 `SCENEMIND_VISION_MODEL` 后，后端会调用支持图片输入的 OpenAI-compatible 视觉模型，返回场景摘要、物体、动作、画面文字和证据。第一阶段暂不做异常判断和风险等级。

不要这样说：

> 我们自己训练了一个能识别所有教室行为的模型。

也不要这样说：

> 不配置任何模型也能真实识别图片内容。

## 7. 最小配置示例

只跑流程，不接真实模型：

```cmd
cd /d E:\Projects\hackthon-demo\backend
.venv\Scripts\activate
uvicorn app.main:app --reload --port 8010
```

接真实视觉模型：

```cmd
cd /d E:\Projects\hackthon-demo\backend
.venv\Scripts\activate
set SCENEMIND_VISION_API_KEY=你的 API Key
set SCENEMIND_VISION_MODEL=你的视觉模型名
set SCENEMIND_VISION_API_BASE=https://api.openai.com/v1
uvicorn app.main:app --reload --port 8010
```

前端照常启动：

```cmd
cd /d E:\Projects\hackthon-demo\frontend
set VITE_API_BASE=http://localhost:8010
npm run dev
```
