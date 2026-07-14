from app.core.schemas import AgentResult
from app.services.fusion_agent import fuse_agent_results


def test_fusion_collects_content_items():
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

    assert result.scene_type == "classroom"
    assert "object: 学生" in result.content_items
    assert "action: 坐着" in result.content_items

