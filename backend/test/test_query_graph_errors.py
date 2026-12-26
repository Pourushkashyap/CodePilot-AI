import unittest
import sys
from types import ModuleType
from unittest.mock import patch

# Importing the graph's agent modules also imports the production database
# module, which opens a connection pool at import time. These tests only
# exercise graph routing, so keep them independent of PostgreSQL.
database_stub = ModuleType("services.db")
database_stub.get_connection = None
sys.modules["services.db"] = database_stub

import graphs.query_graph as query_graph_module


def _state_update(**updates):
    def node(state):
        return {**state, **updates}

    return node


class QueryGraphErrorRoutingTests(unittest.TestCase):
    def _invoke_graph(self, *, intent_node, retriever_node, expanded_node):
        nodes = {
            "input_guardrail_agent": _state_update(guardrail_decision="safe"),
            "llm_input_guardrail_agent": _state_update(guardrail_blocked=False),
            "answer_cache_lookup_agent": _state_update(cache_hit=False),
            "intent_router_agent": intent_node,
            "retriever_agent": retriever_node,
            "retrieval_guardrail_agent": _state_update(retrieval_sufficient=False),
            "expanded_retriever_agent": expanded_node,
            "context_builder_agent": _state_update(context_built=True),
            "project_overview_context_agent": _state_update(context_built=True),
            "casual_response_agent": _state_update(final_answer="hello"),
            "answer_agent": _state_update(final_answer="answer"),
            "answer_validation_guardrail_agent": _state_update(output_allowed=True),
            "answer_cache_save_agent": _state_update(cache_saved=True),
        }

        with patch.multiple(query_graph_module, **nodes):
            graph = query_graph_module._build_query_graph()
            return graph.invoke({"user_query": "question", "project_id": "project"})

    def test_intent_classification_error_ends_graph(self):
        result = self._invoke_graph(
            intent_node=_state_update(error="intent provider unavailable"),
            retriever_node=_state_update(error="retriever should not run"),
            expanded_node=_state_update(error="expanded retriever should not run"),
        )

        self.assertEqual(result["error"], "intent provider unavailable")

    def test_initial_retrieval_error_ends_graph(self):
        result = self._invoke_graph(
            intent_node=_state_update(query_intent="specific", error=None),
            retriever_node=_state_update(
                error="embedding provider unavailable", retrieval_attempts=0
            ),
            expanded_node=_state_update(error="expanded retriever should not run"),
        )

        self.assertEqual(result["error"], "embedding provider unavailable")

    def test_expanded_retrieval_error_ends_graph(self):
        result = self._invoke_graph(
            intent_node=_state_update(query_intent="specific", error=None),
            retriever_node=_state_update(
                error=None, retrieval_attempts=1, retrieved_chunks=[]
            ),
            expanded_node=_state_update(
                error="expanded embedding provider unavailable", retrieval_attempts=2
            ),
        )

        self.assertEqual(result["error"], "expanded embedding provider unavailable")

    def test_successful_intents_keep_their_existing_routes(self):
        for intent in ("specific", "broad", "casual"):
            with self.subTest(intent=intent):
                self.assertEqual(
                    query_graph_module._route_by_intent({"query_intent": intent}),
                    intent,
                )

    def test_successful_retrieval_keeps_existing_expand_and_stop_routes(self):
        self.assertEqual(
            query_graph_module._route_after_retrieval_guard(
                {"retrieval_sufficient": True, "retrieval_attempts": 1}
            ),
            "sufficient",
        )
        self.assertEqual(
            query_graph_module._route_after_retrieval_guard(
                {"retrieval_sufficient": False, "retrieval_attempts": 1}
            ),
            "expand",
        )
        self.assertEqual(
            query_graph_module._route_after_retrieval_guard(
                {"retrieval_sufficient": False, "retrieval_attempts": 2}
            ),
            "insufficient",
        )


if __name__ == "__main__":
    unittest.main()
