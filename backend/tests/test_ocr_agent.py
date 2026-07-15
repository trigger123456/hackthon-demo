import os
import unittest
from unittest.mock import patch

from app.core.schemas import FrameRef
from app.services.ocr_agent import analyze_ocr


class OcrAgentTest(unittest.TestCase):
    def test_disabled_ocr_does_not_run_adapter(self):
        result = analyze_ocr("task_test", frames=[])

        self.assertEqual(result.texts, [])
        self.assertEqual(result.metadata["mode"], "disabled")
        self.assertIn("未开启增强文字识别", result.summary)

    def test_without_model_config_returns_adapter_pending(self):
        frames = [
            FrameRef(
                frame_id="frame_0001",
                timestamp=0.0,
                url="/static/tasks/test/frames/frame_0001.png",
                path="unused.png",
            )
        ]

        with patch.dict(os.environ, {}, clear=True):
            result = analyze_ocr("task_test", frames, enabled=True)

        self.assertEqual(result.texts, [])
        self.assertEqual(result.metadata["mode"], "adapter_pending")
        self.assertIn("未启用真实模型", result.summary)


if __name__ == "__main__":
    unittest.main()
