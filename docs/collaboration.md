# 双人协作流程

## 角色分工

### A：前端与展示负责人

负责：

- 文件上传页面。
- 图片/视频预览。
- 分析结果展示。
- 关键帧展示。
- 证据列表展示。
- Demo 讲解材料。

主要目录：

```text
frontend/src/
```

### B：后端与 AI 管线负责人

负责：

- FastAPI 接口。
- 文件保存和任务 ID。
- Vision / Audio / OCR / Fusion / QA 模块。
- 后续接入真实模型。
- API 返回结构稳定。

主要目录：

```text
backend/app/
```

## 协作原则

1. 先固定 `/api/analyze` 的返回 JSON。
2. 后端先用 mock 跑通，前端不要等真实模型。
3. 每个 Agent 只能通过 JSON 输入输出协作。
4. 前端不要依赖后端内部文件结构，只依赖 API。
5. 后端替换模型时不要改 API 字段名。

## 当前可直接分工的任务

### 前端方向

- 优化上传区和文件预览。
- 给模块结果增加折叠面板。
- 给关键帧增加点击放大。
- 把报告链接做成下载按钮。
- 增加空状态、错误状态、加载进度。

### 后端方向

- 在 `frame_extraction_service.py` 接入 OpenCV 抽帧。
- 在 `vision_agent.py` 接入多模态大模型。
- 在 `audio_agent.py` 接入 Whisper 或 faster-whisper。
- 在 `ocr_agent.py` 接入 PaddleOCR 或 EasyOCR。
- 在 `fusion_agent.py` 优化结构化融合 Prompt。

两个人修改时，尽量保持 `backend/app/core/schemas.py` 和 `frontend/src/types.ts` 同步。

## Hackathon 时间线

### 第 0-1 小时

- 确认 MVP 只做内容识别。
- 确认接口字段。
- 准备 2-3 个教室/会议室素材。

### 第 1-4 小时

- A 跑通前端页面和 mock 展示。
- B 跑通 FastAPI 和 `/api/analyze`。

### 第 4-8 小时

- B 接入图片关键帧保存、真实图像理解或 OCR。
- A 优化结果展示和证据区。

### 第 8-12 小时

- 接入音频或语音转写。
- 调整 Fusion 和 QA 输出。
- 准备答辩演示脚本。

### 最后 2 小时

- 固定 Demo 样例。
- 截图或录屏备用。
- 准备架构图、模块分工、后续扩展说明。
