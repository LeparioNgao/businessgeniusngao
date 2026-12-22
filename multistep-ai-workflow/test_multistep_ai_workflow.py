import unittest
from unittest.mock import Mock

import multistep_ai_workflow as workflow


class FakeClient:
    def __init__(self, outputs):
        self.outputs = iter(outputs)
        self.chat = Mock()
        self.chat.completions = Mock()
        self.chat.completions.create.side_effect = lambda **kwargs: Mock(
            choices=[Mock(message=Mock(content=next(self.outputs)))]
        )


class WorkflowTests(unittest.TestCase):
    def test_pipeline_runs_three_steps_in_order(self):
        client = FakeClient(["Raw Kenyan market research", "- Point 1\n- Point 2", "A polished brief."])

        result = workflow.run_pipeline("M-Pesa payment trends among Nairobi SMEs", client)

        self.assertEqual(result, "A polished brief.")
        self.assertEqual(client.chat.completions.create.call_count, 3)

    def test_three_test_topics_are_supported(self):
        for topic in (
            "M-Pesa payment trends among Nairobi SMEs",
            "Agricultural financing options for smallholder farmers in Rift Valley",
            "Competitor analysis: Jumia vs Kilimall e-commerce Kenya",
        ):
            with self.subTest(topic=topic):
                client = FakeClient(["Research", "Summary", "Final brief"])
                self.assertEqual(workflow.run_pipeline(topic, client), "Final brief")

    def test_empty_topic_fails_cleanly(self):
        self.assertEqual(
            workflow.run_pipeline("   ", Mock()),
            "Pipeline failed. Topic is required.",
        )

    def test_research_rejects_empty_input(self):
        with self.assertRaises(ValueError):
            workflow.research("", Mock())

    def test_failure_is_reported_at_research_step(self):
        client = Mock()
        client.chat.completions.create.side_effect = RuntimeError("provider unavailable")
        result = workflow.run_pipeline("Test topic", client)
        self.assertIn("failed at research", result)

    def test_offline_pipeline_completes_without_api_key(self):
        result = workflow.run_pipeline("Kenyan market topic", None)
        self.assertIn("Executive context", result)


if __name__ == "__main__":
    unittest.main()
