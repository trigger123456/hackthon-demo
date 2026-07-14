import unittest

from app.core.schemas import AgentResult
from app.services.fusion_agent import fuse_agent_results
from app.services.qa_agent import answer_question


class FusionAgentTest(unittest.TestCase):
    def test_fusion_collects_content_items(self):
        result = fuse_agent_results(
            task_id="task_test",
            agent_results=[
                AgentResult(
                    modality="vision",
                    summary="画面中有人和课桌",
                    scene_type="classroom",
                    objects=["学生"],
                    actions=["坐着"],
                    confidence=0.8,
                )
            ],
        )

        self.assertEqual(result.scene_type, "classroom")
        self.assertIn("object: 学生", result.content_items)
        self.assertIn("action: 坐着", result.content_items)

    def test_qa_declines_risk_judgement_in_mvp(self):
        fusion = fuse_agent_results(
            task_id="task_test",
            agent_results=[AgentResult(modality="vision", summary="画面中有人", scene_type="classroom")],
        )

        answer = answer_question("有没有异常？", fusion=fusion, agent_results=[])

        self.assertIn("当前版本主要做内容识别", answer)
        self.assertIn("不输出异常判断或风险等级", answer)


if __name__ == "__main__":
    unittest.main()
