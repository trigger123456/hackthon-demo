# SceneMind 架构说明

## 为什么不用完整模板直接套

可以参考 `fastapi/full-stack-fastapi-template` 的前后端分层方式，但不建议在 Hackathon MVP 直接整套复制。原因是该模板包含登录、数据库、权限、Docker、邮件、CI/CD 等完整生产能力，短时间内容易压过项目主体。

本项目采用更轻的结构：

```text
React/Vite UI
  -> FastAPI /api/analyze
  -> Pipeline
  -> Vision Agent
  -> Audio Agent
  -> OCR Agent
  -> Fusion Agent
  -> QA Agent
```

每个 Agent 都是可替换模块，第一版返回 mock 结果，后续可以替换为真实模型。

## 模块边界

- `api/`: 只处理 HTTP 请求和响应。
- `core/`: 放全局配置、数据结构、文件存储。
- `services/`: 放业务管线和 AI 模块。
- `frontend/src/types.ts`: 与后端 API 保持一致的前端类型。

## 后续接入真实模型的位置

- 视频抽帧：`backend/app/services/frame_extraction_service.py`
- 视觉理解：`backend/app/services/vision_agent.py`
- 音频分析：`backend/app/services/audio_agent.py`
- OCR：`backend/app/services/ocr_agent.py`
- 融合摘要：`backend/app/services/fusion_agent.py`
- 问答：`backend/app/services/qa_agent.py`

