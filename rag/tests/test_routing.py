import json
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock

import pytest
from langchain_core.exceptions import OutputParserException

from rag.routing import (
    GraphIntent,
    ModelRoute,
    RelationshipType,
    Route,
    RouteDecision,
    RouteReason,
    classify_question,
    create_route_classifier,
)


QUESTION = "How is model_validate connected to Pydantic in the saved graph?"
GRAPH_REQUEST = {
    "intent": "outgoing_path",
    "relationship": "BELONGS_TO",
    "mentions": [{"name": " model_validate ", "namespace": "pydantic"}, {"name": "Pydantic"}],
}


@pytest.mark.parametrize("route", [Route.GRAPH, Route.HYBRID])
def test_selected_route_carries_validated_graph_request(route):
    decision = classify_question(QUESTION, lambda _: {
        "route": route, "abstain": False, "graph_request": GRAPH_REQUEST,
    })

    assert decision.route == route
    assert decision.reason == RouteReason.SELECTED
    assert decision.graph_request.intent == GraphIntent.OUTGOING_PATH
    assert decision.graph_request.relationship == RelationshipType.BELONGS_TO
    assert [(mention.name, mention.namespace) for mention in decision.graph_request.mentions] == [
        ("model_validate", "pydantic"), ("Pydantic", None),
    ]


@pytest.mark.parametrize("route", list(Route))
def test_selected_route_can_leave_graph_request_unavailable(route):
    decision = classify_question(QUESTION, lambda _: {
        "route": route, "abstain": False, "graph_request": None,
    })

    assert decision == RouteDecision(route, RouteReason.SELECTED)


@pytest.mark.parametrize("graph_request", [None, GRAPH_REQUEST])
def test_abstention_can_only_preserve_a_valid_graph_request(graph_request):
    decision = classify_question(QUESTION, lambda _: {
        "route": None, "abstain": True, "graph_request": graph_request,
    })

    assert decision.route == Route.HYBRID
    assert decision.reason == RouteReason.ABSTAINED
    assert (decision.graph_request is not None) == (graph_request is not None)


@pytest.mark.parametrize("output", [
    None,
    {"route": "unknown", "abstain": False, "graph_request": None},
    {"route": "graph", "abstain": False},
    {"route": "graph", "abstain": True, "graph_request": None},
    {"route": "graph", "abstain": "false", "graph_request": None},
    {"route": "vector", "abstain": False, "graph_request": GRAPH_REQUEST},
])
def test_invalid_output_falls_back_without_graph_request(output):
    assert classify_question(QUESTION, lambda _: output) == RouteDecision(
        Route.HYBRID, RouteReason.INVALID_OUTPUT,
    )


@pytest.mark.parametrize("changes", [
    {"intent": "unknown"},
    {"relationship": "PROVIDES"},
    {"mentions": []},
    {"mentions": [{"name": "Pydantic"}]},
    {"mentions": [{"name": "Pydantic"}] * 3},
    {"intent": "incoming_neighbors"},
    {"mentions": [{"name": " "}, {"name": "Pydantic"}]},
    {"mentions": [{"name": "a" * 129}, {"name": "Pydantic"}]},
    {"cypher": "RETURN 1"},
])
def test_invalid_graph_request_is_discarded(changes):
    output = {"route": "graph", "abstain": False, "graph_request": GRAPH_REQUEST | changes}

    assert classify_question(QUESTION, lambda _: output) == RouteDecision(
        Route.HYBRID, RouteReason.INVALID_OUTPUT,
    )


@pytest.mark.parametrize(("error", "reason"), [
    (OutputParserException("Unparseable model response"), RouteReason.INVALID_OUTPUT),
    (TimeoutError("Provider timed out"), RouteReason.CLASSIFIER_ERROR),
])
def test_classifier_errors_have_distinct_reasons(error, reason):
    classifier = Mock(side_effect=error)

    assert classify_question(QUESTION, classifier) == RouteDecision(Route.HYBRID, reason)
    classifier.assert_called_once_with(QUESTION)


def test_structured_classifier_uses_only_calibration_examples():
    model = Mock()
    structured = model.with_structured_output.return_value
    structured.invoke.return_value = {
        "parsing_error": None,
        "parsed": ModelRoute(route=Route.VECTOR, abstain=False, graph_request=None),
    }
    classifier = create_route_classifier(model)
    question = "How do I declare excluded class attributes?"

    assert classify_question(question, classifier) == RouteDecision(Route.VECTOR, RouteReason.SELECTED)
    model.with_structured_output.assert_called_once_with(ModelRoute, method="json_schema", include_raw=True)
    prompt, user_message = structured.invoke.call_args.args[0]
    assert user_message == ("human", question)
    fixture_path = Path(__file__).resolve().parents[1] / "evaluation/routing_seed.json"
    fixture = json.loads(fixture_path.read_text(encoding="utf-8"))
    assert all(row["question"] in prompt[1] for row in fixture["calibration"])
    assert all(row["question"] not in prompt[1] for row in fixture["held_out"])


def test_structured_parse_failure_is_invalid_output():
    structured = Mock()
    structured.invoke.return_value = {"parsing_error": ValueError("Invalid schema"), "parsed": None}
    model = SimpleNamespace(with_structured_output=Mock(return_value=structured))

    assert classify_question(QUESTION, create_route_classifier(model)) == RouteDecision(
        Route.HYBRID, RouteReason.INVALID_OUTPUT,
    )
