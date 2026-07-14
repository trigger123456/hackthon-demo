import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from PIL import Image

from app.core.schemas import FrameRef
from app.services.vision_agent import analyze_vision


class VisionAgentTest(unittest.TestCase):
    def test_local_probe_does_not_fake_classroom_objects(self):
        with tempfile.TemporaryDirectory() as tmp:
            image_path = Path(tmp) / "plain.png"
            Image.new("RGB", (80, 40), color=(20, 120, 200)).save(image_path)
            frames = [
                FrameRef(
                    frame_id="frame_0001",
                    timestamp=0.0,
                    url="/static/tasks/test/frames/frame_0001.png",
                    path=str(image_path),
                )
            ]

            with patch.dict(os.environ, {}, clear=True):
                result = analyze_vision("task_test", frames, image_path)

        self.assertEqual(result.scene_type, "unknown")
        self.assertEqual(result.objects, [])
        self.assertEqual(result.actions, [])
        self.assertEqual(result.metadata["mode"], "local_probe")
        self.assertIn("不猜测具体人物、物体、场景或动作", result.summary)


if __name__ == "__main__":
    unittest.main()
