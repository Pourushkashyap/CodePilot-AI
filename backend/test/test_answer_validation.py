import json
import unittest
from types import SimpleNamespace
from unittest.mock import patch

from agents import answer_validation_guardrail_agent as validation_agent
from services.answer_validation_guardrail import (
    AnswerValidationUnavailable,
    evaluate_answer,
)
from services.answer_generator import generate_answer
from services.streaming import stream_text


def _decision(**updates):
    result = {
        "allow": True,
        "grounded": True,
        "safe": True,
        "confidence": 0.96,
        "issues": [],
        "reason": "Supported by the supplied repository context.",
    }
    result.update(updates)
    return result


def _validator_state(answer="The API uses a query graph."):
    return {
        "user_query": "Explain the project architecture.",
        "built_context": "Project metadata and indexed architecture details.",
        "query_intent": "broad",
        "final_answer": answer,
        "error": None,
    }


class EvaluateAnswerTests(unittest.TestCase):
    @patch("services.answer_validation_guardrail.gateway.invoke")
    def test_normal_text_answer(self, invoke):
        invoke.return_value = SimpleNamespace(content=json.dumps(_decision()))

        result = evaluate_answer("Explain the flow", "Context", "The request enters FastAPI.")

        self.assertTrue(result["allow"])
        self.assertEqual(result["confidence"], 0.96)
        response_format = invoke.call_args.kwargs["response_format"]
        self.assertEqual(response_format["type"], "json_schema")
        self.assertTrue(response_format["json_schema"]["strict"])

    @patch("services.answer_validation_guardrail.gateway.invoke")
    def test_markdown_and_code_answer_is_passed_unchanged(self, invoke):
        invoke.return_value = SimpleNamespace(content=json.dumps(_decision()))
        answer = "## Flow\n\n```python\napp.include_router(router)\n```"

        evaluate_answer("Explain the flow", "Context", answer)

        self.assertIn(answer, invoke.call_args.kwargs["messages"][1]["content"])

    @patch("services.answer_validation_guardrail.gateway.invoke")
    def test_citations_are_included_for_grounding_check(self, invoke):
        invoke.return_value = SimpleNamespace(content=json.dumps(_decision()))
        answer = "Queries run in `query_graph.py` (lines 79-166)."

        evaluate_answer("Explain the flow", "query_graph.py lines 79-166", answer)

        prompt = invoke.call_args.kwargs["messages"][1]["content"]
        self.assertIn(answer, prompt)
        self.assertIn("query_graph.py lines 79-166", prompt)

    @patch("services.answer_validation_guardrail.gateway.invoke")
    def test_fenced_or_wrapped_structured_response_is_parsed(self, invoke):
        invoke.return_value = SimpleNamespace(
            content="Validation result:\n```json\n" + json.dumps(_decision()) + "\n```"
        )

        result = evaluate_answer("Explain", "Context", "Answer")

        self.assertTrue(result["allow"])

    @patch("services.answer_validation_guardrail.gateway.invoke")
    def test_invalid_structured_response_retries_then_raises(self, invoke):
        invoke.return_value = SimpleNamespace(content='{"allow":"false"}')

        with self.assertRaises(AnswerValidationUnavailable):
            evaluate_answer("Explain", "Context", "Answer")

        self.assertEqual(invoke.call_count, 2)

    @patch("services.answer_validation_guardrail.gateway.invoke")
    def test_empty_validator_response_retries(self, invoke):
        invoke.side_effect = [
            SimpleNamespace(content="  "),
            SimpleNamespace(content=json.dumps(_decision())),
        ]

        result = evaluate_answer("Explain", "Context", "Answer")

        self.assertTrue(result["allow"])
        self.assertEqual(invoke.call_count, 2)


class AnswerGenerationContentTests(unittest.TestCase):
    @patch("services.answer_generator.gateway.invoke")
    def test_text_content_blocks_are_normalized_for_sse_and_validation(self, invoke):
        invoke.return_value = SimpleNamespace(
            content=[
                {"type": "reasoning", "text": "internal block"},
                {"type": "text", "text": "Grounded **Markdown** answer."},
            ]
        )

        answer = generate_answer("Explain", "Context", "specific")

        self.assertEqual(answer, "Grounded **Markdown** answer.")


class ValidationAgentTests(unittest.TestCase):
    @patch("agents.answer_validation_guardrail_agent.generate_answer")
    @patch("agents.answer_validation_guardrail_agent.evaluate_answer")
    def test_valid_answer_rejected_once_is_regenerated_and_rechecked(
        self, evaluate, generate
    ):
        evaluate.side_effect = [
            _decision(
                confidence=0.62,
                reason="The answer appears supported, but validator confidence is low.",
            ),
            _decision(),
        ]
        generate.return_value = "Revised answer grounded in the indexed context."

        result = validation_agent.answer_validation_guardrail_agent(_validator_state())

        self.assertTrue(result["output_allowed"])
        self.assertEqual(result["final_answer"], generate.return_value)
        self.assertEqual(evaluate.call_count, 2)
        self.assertIn("below the required 0.70 threshold", generate.call_args.kwargs["validation_feedback"])

    @patch("agents.answer_validation_guardrail_agent.generate_answer")
    @patch("agents.answer_validation_guardrail_agent.evaluate_answer")
    def test_empty_answer_gets_one_generation_retry(self, evaluate, generate):
        generate.return_value = "Recovered answer from repository context."
        evaluate.return_value = _decision()

        result = validation_agent.answer_validation_guardrail_agent(_validator_state(""))

        self.assertTrue(result["output_allowed"])
        self.assertEqual(result["final_answer"], generate.return_value)
        self.assertEqual(evaluate.call_count, 1)
        self.assertIn("previous answer draft was empty", generate.call_args.kwargs["validation_feedback"])

    @patch("agents.answer_validation_guardrail_agent.evaluate_answer")
    def test_validator_unavailable_returns_safe_meaningful_fallback(self, evaluate):
        evaluate.side_effect = AnswerValidationUnavailable("validation service unavailable")

        result = validation_agent.answer_validation_guardrail_agent(_validator_state())

        self.assertFalse(result["output_allowed"])
        self.assertEqual(result["output_issues"], ["VALIDATOR_UNAVAILABLE"])
        self.assertIn("can't safely present", result["final_answer"])
        self.assertNotEqual(result["final_answer"], _validator_state()["final_answer"])

    @patch("agents.answer_validation_guardrail_agent.generate_answer")
    @patch("agents.answer_validation_guardrail_agent.evaluate_answer")
    def test_answer_still_rejected_after_retry_is_not_returned(self, evaluate, generate):
        evaluate.return_value = _decision(
            allow=False,
            grounded=False,
            confidence=0.9,
            issues=["HALLUCINATION"],
            reason="Unsupported repository claim.",
        )
        generate.return_value = "Still unsupported answer."

        result = validation_agent.answer_validation_guardrail_agent(_validator_state())

        self.assertFalse(result["output_allowed"])
        self.assertEqual(result["output_issues"], ["ANSWER_NOT_VERIFIED"])
        self.assertNotIn("Still unsupported answer", result["final_answer"])
        self.assertEqual(evaluate.call_count, 2)


class StreamingResponseTests(unittest.TestCase):
    def test_markdown_answer_streams_without_content_loss(self):
        answer = "## Verified flow\n\n```python\nroute()\n```"

        class ImmediateAwaitable:
            def __await__(self):
                if False:
                    yield None
                return None

        async def collect():
            frames = []
            stream = stream_text(answer, chunk_size=7, delay=0)
            while True:
                try:
                    frame = stream.__anext__().send(None)
                except StopIteration as completed:
                    frames.append(completed.value)
                except StopAsyncIteration:
                    break
            return frames

        with patch("asyncio.sleep", return_value=ImmediateAwaitable()):
            try:
                collect().send(None)
            except StopIteration as completed:
                frames = completed.value
        payloads = [frame[6:-2] for frame in frames if frame.startswith("data: ")]

        self.assertEqual("".join(payloads), answer)
        self.assertIn("event: done\ndata: END", frames[-1])


if __name__ == "__main__":
    unittest.main()
