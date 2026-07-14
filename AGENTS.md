# 多模态场景理解助手 Agents 协作文档

## 1. 项目定位

项目名称暂定：**SceneMind：多模态场景内容识别助手**

选题方向：**语言与多模态感知**

项目目标：

> 面向真实教室、实验室、会议室等场景，系统先从图片或视频中提取最基础的视觉、声音、文字线索，回答“画面里有什么、人在做什么、听到了什么、识别到了哪些文字”。第一阶段先做稳定的内容识别闭环，暂不把“异常判断”“风险评估”“主动澄清”作为 MVP 必做能力。

这个项目第一阶段不要做得过重，核心亮点先收敛为：

- 视觉：看见场景中有什么人、物体、基础动作和场景类型。
- 声音：听见是否有人声、讲解声、背景声，并可选转写语音。
- 文字：识别画面中的屏幕、黑板、标牌、PPT 或提示文字。
- 上下文：把视觉、声音、文字线索合成一个简洁场景摘要。
- 语言：用自然语言回答用户关于内容识别的问题，并说明依据来自哪里。

暂缓到第二阶段的能力：

- 异常判断：例如摔倒、冲突、危险物品、异常声响。
- 风险评估：例如风险等级、处置建议、告警规则。
- 主动澄清：例如用户问“有没有异常”时追问关注维度。
- 复杂行为分析：例如学生注意力、课堂秩序、长时间行为跟踪。

一句话介绍：

> 系统先把图片或视频中的人、物、动作、声音和文字识别出来，再用自然语言给出有依据的场景内容摘要。

## 2. 推荐技术路线

### 2.1 推荐语言

主推荐：**Python + TypeScript**

- Python：负责 AI 推理、视频处理、音频处理、OCR、后端 API。
- TypeScript：负责前端页面、上传交互、结果展示、状态管理。

如果时间紧，可以先只用 Python + Streamlit 或 Gradio 做单体 Demo；如果想做成更像工程项目，建议使用 FastAPI + React/Vue。

### 2.2 推荐架构

MVP 推荐：

- 前端：React / Vue
- 后端：FastAPI
- 视频处理：OpenCV + ffmpeg
- 视觉理解：多模态大模型 API 生成场景描述；YOLO / Ultralytics 作为后续增强
- 音频识别：Whisper / faster-whisper，可先做可选模块
- OCR：PaddleOCR / EasyOCR，可先做可选模块
- 多模态融合：自定义 Fusion Service，把各模块摘要合并成统一结果
- 问答推理：QA Agent 基于结构化内容摘要回答问题
- 数据存储：SQLite / JSON 文件 / 本地文件夹

后期增强：

- 任务队列：Celery / RQ / FastAPI BackgroundTasks
- 缓存：Redis
- 向量检索：Chroma / FAISS / Milvus
- 工作流编排：LangGraph / Haystack Pipeline
- 可观测性：日志、耗时统计、模块状态追踪

## 3. 可参考的开源框架

### 3.1 LangChain / LangGraph

适合做 LLM 应用、工具调用、Agent 工作流和可控流程编排。

推荐用法：

- 不要一开始就把所有模块都写成复杂 Agent。
- MVP 不需要一开始引入 LangGraph，普通函数调用或 FastAPI Service 编排即可。
- 后期可以用 LangGraph 编排 `Vision -> Audio -> OCR -> Fusion -> Clarification -> QA` 的状态流。
- 适合后期加入多轮追问、人工确认、失败重试、状态保存。

参考：

- LangChain GitHub: https://github.com/langchain-ai/langchain
- LangGraph GitHub: https://github.com/langchain-ai/langgraph

### 3.2 Haystack

适合做模块化 Pipeline、RAG、问答、检索、路由和生产化 LLM 应用。

推荐用法：

- 如果项目重点想突出“模块化工程”和“可维护流程”，Haystack 很适合。
- 可以把视觉摘要、音频摘要、OCR 文本都变成 Pipeline 中的组件。
- 适合做可解释、可追踪的上下文工程。

参考：

- Haystack GitHub: https://github.com/deepset-ai/haystack

### 3.3 LlamaIndex

适合做文档解析、索引、RAG 和知识增强问答。

推荐用法：

- 如果后期要支持上传课程资料、实验手册、规章文档，再结合视频场景进行问答，可以引入 LlamaIndex。
- 当前 MVP 如果只做场景视频理解，LlamaIndex 不是第一优先级。

参考：

- LlamaIndex GitHub: https://github.com/run-llama/llama_index

### 3.4 CrewAI / AutoGen

适合做多智能体协作。

推荐用法：

- 适合答辩展示“多个专家协作判断”的概念。
- 但 MVP 阶段不建议重度依赖，否则容易变成框架演示，而不是场景理解系统。
- 可以后期包装为：视觉分析 Agent、音频分析 Agent、OCR Agent、风险评估 Agent、报告生成 Agent。

参考：

- CrewAI GitHub: https://github.com/crewAIInc/crewAI
- AutoGen GitHub: https://github.com/microsoft/autogen

### 3.5 视觉、音频、OCR 工具

视觉：

- OpenCV：视频抽帧、图像预处理、基础计算机视觉。
- Ultralytics YOLO：目标检测、分割、姿态估计、目标跟踪。

音频：

- Whisper：语音识别、语言识别、音频转文字。
- faster-whisper：更快的 Whisper 推理实现，可作为后续优化。

OCR：

- PaddleOCR：中文和多语言 OCR、图片/PDF 到结构化数据。
- EasyOCR：轻量 OCR 备选。

参考：

- OpenCV GitHub: https://github.com/opencv/opencv
- Ultralytics GitHub: https://github.com/ultralytics/ultralytics
- Whisper GitHub: https://github.com/openai/whisper
- PaddleOCR GitHub: https://github.com/PaddlePaddle/PaddleOCR

## 4. 核心模块拆分

### 4.1 Input Service

职责：

- 接收图片或视频上传。
- 生成 `task_id`。
- 保存原始文件。
- 判断输入类型：image / video。
- 创建任务状态。

输入：

```json
{
  "file_path": "uploads/demo.mp4",
  "input_type": "video",
  "user_question": "画面里有什么？现在正在发生什么？"
}
```

输出：

```json
{
  "task_id": "task_001",
  "input_type": "video",
  "status": "created"
}
```

### 4.2 Frame Extraction Service

职责：

- 从视频中抽取关键帧。
- 支持按固定间隔抽帧，例如每 2 秒一帧。
- 支持后期升级为基于画面变化的关键帧抽取。

输出：

```json
{
  "task_id": "task_001",
  "frames": [
    {
      "frame_id": "frame_0001",
      "timestamp": 0.0,
      "path": "data/task_001/frames/frame_0001.jpg"
    }
  ]
}
```

### 4.3 Vision Agent

职责：

- 分析图片或关键帧。
- 识别场景类型，例如教室、实验室、会议室、走廊。
- 识别人、物体、基础动作和场景类型。
- 输出结构化视觉事件。

建议优先级：

- MVP：使用多模态大模型生成场景描述、人物/物体列表和基础动作。
- 增强版：加入 YOLO 做目标检测，提升可解释性。

输出：

```json
{
  "modality": "vision",
  "summary": "画面中多人坐在座位上，前方有人正在讲解。",
  "scene_type": "classroom",
  "events": [
    {
      "type": "teaching",
      "description": "多人正在上课",
      "timestamp": 0.0,
      "confidence": 0.86
    }
  ],
  "objects": ["学生", "教师", "课桌", "投影屏幕"],
  "evidence": [
    {
      "type": "frame",
      "path": "data/task_001/frames/frame_0001.jpg",
      "timestamp": 0.0
    }
  ]
}
```

### 4.4 Audio Agent

职责：

- 从视频中提取音频。
- 判断是否有人声、讲解声、背景噪声。
- 可选：把语音转成文字。
- 第一阶段不做尖叫、警报、碰撞声等复杂音频事件分类。

建议优先级：

- MVP：提取音频 + Whisper 转写 + 简单人声/静音检测。
- 增强版：加入音频事件分类模型。

输出：

```json
{
  "modality": "audio",
  "summary": "检测到连续人声，背景噪声较低。",
  "transcript": "同学们看这里，这个公式表示...",
  "events": [
    {
      "type": "speech",
      "description": "持续讲解声",
      "start": 0.0,
      "end": 15.0,
      "confidence": 0.82
    }
  ],
  "evidence": [
    {
      "type": "audio_segment",
      "path": "data/task_001/audio.wav",
      "start": 0.0,
      "end": 15.0
    }
  ]
}
```

### 4.5 OCR Agent

职责：

- 识别画面中的文字。
- 提取黑板、投影、PPT、标识牌、警示牌等文本线索。
- 为场景内容摘要提供上下文。

输出：

```json
{
  "modality": "ocr",
  "summary": "画面中识别到课程相关文字。",
  "texts": [
    {
      "text": "机器学习导论",
      "timestamp": 0.0,
      "confidence": 0.91
    }
  ],
  "evidence": [
    {
      "type": "frame_region",
      "path": "data/task_001/frames/frame_0001.jpg",
      "bbox": [120, 80, 460, 160]
    }
  ]
}
```

### 4.6 Fusion Agent

职责：

- 汇总 Vision、Audio、OCR 的结果。
- 形成统一事件时间线。
- 判断多模态证据是否互相支持或互相冲突。
- 输出最终结构化场景内容理解结果。

关键原则：

- 所有结论必须尽量绑定证据。
- 第一阶段只做内容摘要，不输出风险等级。
- 不要让 LLM 凭空补充画面中没有证据支持的细节。

输出：

```json
{
  "task_id": "task_001",
  "scene_type": "classroom",
  "global_summary": "该视频展示了正常课堂教学场景，画面中多人上课，音频中有持续讲解声，画面文字与课程内容相关。",
  "timeline": [
    {
      "start": 0.0,
      "end": 15.0,
      "event": "课堂讲解",
      "evidence": ["vision:event:teaching", "audio:event:speech", "ocr:text:机器学习导论"]
    }
  ],
  "content_items": [
    "多人在教室内",
    "前方有人讲解",
    "音频中有持续人声",
    "画面文字与课程内容相关"
  ],
  "confidence": 0.84
}
```

### 4.7 二期增强模块占位

以下能力第一阶段暂不实现，只在后续有时间时再补：

- Risk Rule Engine：异常规则、风险等级、处置建议。
- Clarification Agent：当用户问题模糊时主动追问关注维度。
- 行为分析：学生注意力、课堂秩序、长时间行为跟踪。
- 复杂声音识别：尖叫、警报、碰撞声等音频事件分类。

第一阶段如果用户问“有没有异常”，系统只说明当前版本范围，并返回客观内容摘要：

> 当前版本主要做场景内容识别，可以说明画面里有什么、人物在做什么、音频和文字内容是什么。异常判断和风险等级需要在后续版本接入规则引擎后再输出。

### 4.8 QA Agent

职责：

- 接收用户自然语言问题。
- 基于 Fusion Agent 的结构化结果回答。
- 回答时说明证据来源。
- MVP 阶段优先回答内容识别类问题，例如“画面里有哪些人？”“他们在做什么？”“音频里说了什么？”“画面上有什么文字？”
- 暂不回答风险等级、严重程度、是否异常等判断型问题。
- 如果用户问异常或风险，说明当前版本只支持内容识别，并给出已识别到的客观内容。

输入：

```json
{
  "task_id": "task_001",
  "question": "画面里有什么？现在正在发生什么？",
  "fusion_result": {},
  "dialogue_state": {
    "turn_count": 1
  }
}
```

输出：

```json
{
  "answer": "画面展示的是课堂教学场景。可以看到多名学生坐在教室内，前方有人正在讲解；音频中检测到持续人声；OCR 识别到课程相关文字。",
  "evidence": [
    "视觉证据：多人坐在教室内，前方有人讲解",
    "音频证据：检测到持续人声，背景噪声较低",
    "文字证据：识别到课程标题"
  ]
}
```

如果用户追问“有没有异常”，MVP 示例输出：

```json
{
  "answer": "当前版本主要做内容识别，还不输出异常判断或风险等级。从已识别内容看，画面中是课堂教学场景：多名学生在座位上，前方有人讲解，音频中有人声，画面中有课程相关文字。",
  "evidence": [
    "视觉证据：教室内有多人和课桌",
    "音频证据：检测到人声",
    "文字证据：识别到课程相关文字"
  ]
}
```

### 4.9 Report Agent

职责：

- 生成内容识别报告。
- 输出场景摘要、识别内容、证据和可选转写文本。
- 可导出 Markdown / PDF。

报告结构：

- 基本信息：任务 ID、上传时间、文件名。
- 场景摘要。
- 多模态证据。
- 事件时间线。
- 画面内容：人物、物体、动作、场景类型。
- 音频内容：是否有人声、转写文本。
- OCR 内容：屏幕、黑板、PPT 或标牌文字。

## 5. 推荐目录结构

```text
hackthon-demo/
  agents.md
  README.md
  backend/
    app/
      main.py
      api/
        routes_upload.py
        routes_task.py
        routes_qa.py
      core/
        config.py
        schemas.py
        storage.py
      services/
        input_service.py
        frame_extraction_service.py
        vision_agent.py
        audio_agent.py
        ocr_agent.py
        fusion_agent.py
        qa_agent.py
        report_agent.py
      prompts/
        vision_prompt.txt
        fusion_prompt.txt
        qa_prompt.txt
      data/
        uploads/
        tasks/
    tests/
  frontend/
    src/
      pages/
      components/
      api/
      types/
  docs/
    demo-script.md
    architecture.md
```

二期增强时再补充：

- `services/risk_rule_engine.py`
- `services/clarification_agent.py`
- `core/dialogue_state.py`
- `prompts/clarification_prompt.txt`

## 6. MVP 范围

第一阶段先做一个能稳定展示的“内容识别闭环”：

1. 上传一段教室视频或图片。
2. 如果是视频，抽取关键帧并提取音频。
3. Vision Agent 生成视觉摘要：场景类型、人物、物体、基础动作。
4. Audio Agent 生成声音摘要：是否有人声、可选语音转写。
5. OCR Agent 识别画面文字。
6. Fusion Agent 合并视觉、音频、OCR 的内容摘要。
7. QA Agent 回答内容识别问题，例如“画面里有什么？”“他们在做什么？”“音频里说了什么？”
8. 前端展示：原视频/图片、关键帧、场景摘要、识别到的人物/物体/文字、证据列表。

MVP 不强求：

- 实时摄像头。
- 高精度行为识别。
- 复杂多 Agent 自主规划。
- 大规模向量数据库。
- 训练自有模型。
- 对每个学生做高精度身份识别或长期跟踪。
- 在证据不足时强行给出确定结论。
- 异常检测、风险等级、处置建议。
- 主动澄清、多轮意图确认。
- 学生注意力分析、课堂秩序分析。
- 尖叫、警报、碰撞声等复杂音频事件分类。

## 7. Demo 样例设计

第一阶段至少准备三个“内容识别”样例，重点展示系统能稳定识别不同输入中的人、物、动作、声音和文字。不要把 Demo 重点放在异常判断上。

### 7.1 教室图片内容识别

用户问题：

> 画面里有什么？

期望回答：

> 这是一个教室场景。画面中可以看到多名学生、课桌、椅子和前方讲台区域。多数人坐在座位上，整体像是在进行课堂教学或听课。

### 7.2 教室视频内容摘要

用户问题：

> 这段视频主要在讲什么？

期望回答：

> 视频展示的是课堂教学场景。关键帧中可以看到学生坐在教室内，前方有人讲解；音频中检测到持续人声，像是在讲课。画面文字中识别到课程或课件相关内容。

### 7.3 OCR 文字识别

用户问题：

> 屏幕或黑板上有什么文字？

期望回答：

> OCR 识别到画面中有课程相关文字，例如“机器学习导论”。这些文字可能来自投影屏幕、PPT 或黑板区域。

### 7.4 用户问异常时的 MVP 回答

用户问题：

> 有没有异常？

期望回答：

> 当前版本主要做内容识别，还不输出异常判断或风险等级。我可以先说明已识别到的内容：这是一个教室场景，画面中有学生、课桌和讲台区域，音频中有人声，画面中可能有课程相关文字。异常检测可以作为后续版本扩展。

## 8. 团队分工建议

### 前端同学

- 文件上传。
- 视频/图片预览。
- 任务状态展示。
- 关键帧展示。
- 问答界面。
- 场景摘要、人物/物体/文字结果展示。
- 证据列表展示，例如关键帧、音频转写、OCR 文本。

### 后端同学

- FastAPI 路由。
- 任务 ID 和任务状态管理。
- 文件存储。
- 模块调用流程。
- API 返回统一格式。
- 任务结果 JSON 保存和读取。

### 视觉同学

- 视频抽帧。
- 图像场景分析。
- 目标检测或多模态模型调用。
- 视觉事件 JSON 输出。

### 音频/OCR 同学

- 视频转音频。
- Whisper 转写。
- 简单人声/静音检测。
- OCR 文本识别。

### 融合/问答同学

- Fusion Agent。
- QA Prompt。
- 报告生成。
- Demo 话术和答辩逻辑。

## 9. 模块接口约定

每个 Agent 都应该返回统一结构，方便替换模型和并行开发。

```json
{
  "modality": "vision | audio | ocr | fusion | qa",
  "summary": "",
  "scene_type": "",
  "objects": [],
  "actions": [],
  "texts": [],
  "transcript": "",
  "events": [],
  "evidence": [],
  "confidence": 0.0,
  "metadata": {}
}
```

禁止模块之间直接读取彼此内部变量。模块之间只通过明确 JSON 通信。

二期扩展异常检测和澄清式问答时，再增加：

```json
{
  "risks": [],
  "risk_level": "",
  "needs_clarification": false,
  "clarification_options": [],
  "dialogue_state": {
    "current_focus": null,
    "turn_count": 1
  }
}
```

## 10. 第一阶段设计原则

第一阶段先识别内容，不急着判断异常。

回答问题时遵循三步：

1. 抽取内容：人、物体、基础动作、声音、文字、时间点。
2. 合并摘要：把视觉、音频、OCR 的结果合成简洁场景描述。
3. 证据解释：说明答案依据来自关键帧、音频转写还是 OCR 文本。

这样答辩时可以说明：

> 系统第一阶段不是黑箱判断“正常/异常”，而是先把多模态证据抽取出来，稳定完成场景内容识别。后续再在这个基础上加入异常规则、澄清式问答和风险评估。

MVP 回答原则：

- 只回答看得见、听得到、识别得到的内容。
- 不输出“高风险”“低风险”“严重/不严重”等等级。
- 不分析学生专注度、课堂秩序或安全责任。
- 证据不足时说“不确定”或“当前画面无法判断”。
- 用户问异常时，先说明当前版本范围，再返回客观内容摘要。

## 11. 后续扩展方向

### 实时感知

- 摄像头实时流。
- 麦克风实时音频。
- WebSocket 推送结果。

### 更强异常检测

- 人员摔倒检测。
- 烟雾/火光检测。
- 人群聚集检测。
- 异常声音分类。
- 风险等级和处置建议。

### 更强问答

- 支持多轮追问。
- 支持引用具体关键帧。
- 支持“为什么这么判断”的解释链。
- 支持用户切换关注维度，例如从“安全异常”切到“学习状态”。
- 支持澄清选项动态生成，而不是固定四个按钮。

### 工程化增强

- Redis 缓存。
- Celery 异步任务。
- Docker 部署。
- 日志与耗时统计。
- 失败重试。

## 12. 最重要的取舍

这个项目的第一目标不是识别所有东西，也不是马上判断异常，而是做出一个合理、稳定、可解释的多模态内容识别框架。

优先保证：

- 场景边界清楚。
- 模块职责清楚。
- 输入输出格式清楚。
- Demo 流程稳定。
- 答辩能讲清楚“多模态融合”在哪里。
- 能清楚说明第一阶段只做内容识别，异常和风险是后续增强。

不建议一开始追求：

- 全场景通用。
- 实时高精度。
- 自训练大模型。
- 复杂多智能体自主决策。
- 过多炫技功能。
