"""Classify a question and validate the inputs for retrieval."""

from collections.abc import Callable, Mapping
from dataclasses import dataclass
from enum import StrEnum
from typing import Annotated, Self

from langchain_core.exceptions import OutputParserException
from langchain_core.language_models import BaseChatModel
from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    StrictBool,
    StringConstraints,
    ValidationError,
    model_validator,
)


class Route(StrEnum):
    GRAPH = "graph"
    VECTOR = "vector"
    HYBRID = "hybrid"


class RouteReason(StrEnum):
    SELECTED = "selected"
    ABSTAINED = "abstained"
    INVALID_OUTPUT = "invalid_output"
    CLASSIFIER_ERROR = "classifier_error"


class GraphIntent(StrEnum):
    OUTGOING_NEIGHBORS = "outgoing_neighbors"
    INCOMING_NEIGHBORS = "incoming_neighbors"
    OUTGOING_PATH = "outgoing_path"
    SHARED_OUTGOING_TARGETS = "shared_outgoing_targets"
    COUNT_INCOMING = "count_incoming"


class RelationshipType(StrEnum):
    USES = "USES"
    BELONGS_TO = "BELONGS_TO"
    EXTENDS = "EXTENDS"


EntityText = Annotated[str, StringConstraints(strict=True, strip_whitespace=True, min_length=1, max_length=128)]


class EntityMention(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    name: EntityText
    namespace: EntityText | None = None


class GraphRequest(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    intent: GraphIntent
    relationship: RelationshipType
    mentions: tuple[EntityMention, ...] = Field(min_length=1, max_length=2)

    @model_validator(mode="after")
    def check_mention_count(self) -> Self:
        two_entity_intents = (GraphIntent.OUTGOING_PATH, GraphIntent.SHARED_OUTGOING_TARGETS)
        expected = 2 if self.intent in two_entity_intents else 1
        if len(self.mentions) != expected:
            raise ValueError(f"{self.intent} requires {expected} entity mentions")
        return self


class ModelRoute(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    route: Route | None
    abstain: StrictBool
    graph_request: GraphRequest | None

    @model_validator(mode="after")
    def check_route(self) -> Self:
        if self.abstain != (self.route is None):
            raise ValueError("An abstention requires a null route")
        if self.route == Route.VECTOR and self.graph_request is not None:
            raise ValueError("A vector route cannot include a graph request")
        return self


@dataclass(frozen=True)
class RouteDecision:
    route: Route
    reason: RouteReason
    graph_request: GraphRequest | None = None


Classifier = Callable[[str], ModelRoute | Mapping[str, object] | None]


ROUTING_PROMPT = """Choose evidence for the user's question and return the structured routing decision.
Use vector for definitions, how-to instructions, and facts explained in a passage.
Use graph for directed relationships, paths, comparisons, and counts in the saved graph.
Use hybrid when the question calls for both graph relationships and passage-level detail.
If the evidence needed is unclear, set abstain to true and route to null.
Set graph_request to null when no supported graph request can be formed. Keep the route
based on the evidence the question calls for, even when its graph operation is unavailable.
Use entity names from the question. Include a namespace only when the question supplies it.
For outgoing_path, put the source mention first and the destination second. The relationship
type applies to every hop. Use shared_outgoing_targets for two sources with a shared target.
Use incoming_neighbors for entities pointing to one target and count_incoming for the count.

Calibration examples:
Question: How can I create a Pydantic model from trusted data and skip validation?
Decision: {"route":"vector","abstain":false,"graph_request":null}

Question: How is model_validate connected to Pydantic in the saved graph?
Decision: {"route":"graph","abstain":false,"graph_request":{"intent":"outgoing_path",
"relationship":"BELONGS_TO","mentions":[{"name":"model_validate"},{"name":"Pydantic"}]}}

Question: Which component handles Pydantic validation, and how can I create a model from trusted data without invoking validation?
Decision: {"route":"hybrid","abstain":false,"graph_request":{"intent":"outgoing_neighbors",
"relationship":"USES","mentions":[{"name":"Pydantic"}]}}
"""


def create_route_classifier(model: BaseChatModel) -> Classifier:
    """Bind the few-shot prompt to a configured chat model."""
    structured = model.with_structured_output(ModelRoute, method="json_schema", include_raw=True)

    def classify(question: str) -> ModelRoute | None:
        response = structured.invoke([("system", ROUTING_PROMPT), ("human", question)])
        if response["parsing_error"] is not None:
            return None
        return response["parsed"]

    return classify


def classify_question(question: str, classifier: Classifier) -> RouteDecision:
    """Return a validated decision, including the reason for any hybrid fallback."""
    try:
        output = classifier(question)
    except (OutputParserException, ValidationError):
        return RouteDecision(Route.HYBRID, RouteReason.INVALID_OUTPUT)
    except Exception:
        return RouteDecision(Route.HYBRID, RouteReason.CLASSIFIER_ERROR)

    try:
        decision = ModelRoute.model_validate(output)
    except ValidationError:
        return RouteDecision(Route.HYBRID, RouteReason.INVALID_OUTPUT)

    if decision.route is None:
        return RouteDecision(Route.HYBRID, RouteReason.ABSTAINED, decision.graph_request)
    return RouteDecision(decision.route, RouteReason.SELECTED, decision.graph_request)
