import unittest

from app.core.schemas import AgentResult, FusionResult
from app.services.context_suggestion_agent import generate_activity_suggestion


class ContextSuggestionAgentTest(unittest.TestCase):
    def test_paper_scene_gets_writing_suggestions(self):
        fusion = FusionResult(
            task_id="task_test",
            scene_type="paper",
            global_summary="画面是论文编辑器，包含 Abstract 和 Introduction。",
            content_items=["text: Abstract", "text: Introduction", "text: Related Work"],
            confidence=0.8,
        )

        suggestion = generate_activity_suggestion(fusion, [])

        self.assertEqual(suggestion.activity_type, "paper_writing")
        self.assertIn("论文", suggestion.current_activity)
        self.assertTrue(any("续写" in item or "引言" in item for item in suggestion.suggestions))

    def test_job_page_gets_job_search_suggestions(self):
        fusion = FusionResult(
            task_id="task_test",
            scene_type="web_page",
            global_summary="画面中有招聘专区、岗位、薪资和公司名称。",
            content_items=["text: 招聘专区", "text: JAVA开发工程师", "text: 5-15K"],
            confidence=0.8,
        )

        suggestion = generate_activity_suggestion(fusion, [])

        self.assertEqual(suggestion.activity_type, "job_search")
        self.assertTrue(any("岗位" in item for item in suggestion.suggestions))


if __name__ == "__main__":
    unittest.main()
