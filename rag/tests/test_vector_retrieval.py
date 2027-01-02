import json
from unittest.mock import MagicMock, Mock, patch

import pytest

from rag.vector_index import DIMENSIONS, MODEL_NAME
from rag.vector_retrieval import HNSW_TOP_K, VectorPassage, retrieve_question_passages


QUESTION = "How do I skip Pydantic validation for trusted data?"
VECTOR = [1.0] + [0.0] * (DIMENSIONS - 1)


@pytest.mark.parametrize(("options", "k", "effort"), [({}, 5, 10), ({"k": 2, "ef_search": 20}, 2, 20)])
def test_question_retrieval_embeds_and_returns_ranked_passages(options, k, effort):
    conn = MagicMock()
    conn.execute.return_value.fetchall.return_value = [
        ("chunk-a", "doc", ["Models"], [], "First passage", 0.1),
        ("chunk-b", "doc", ["Models"], [], "Second passage", 0.2),
    ]
    with patch("rag.vector_retrieval.GoogleGenerativeAIEmbeddings") as factory:
        factory.return_value.embed_query.return_value = VECTOR
        results = retrieve_question_passages(conn, QUESTION, **options)

    factory.assert_called_once_with(model=MODEL_NAME)
    factory.return_value.embed_query.assert_called_once_with(
        QUESTION, task_type="RETRIEVAL_QUERY", output_dimensionality=DIMENSIONS,
    )
    conn.transaction.assert_called_once_with(force_rollback=True)
    conn.execute.assert_any_call("SELECT set_config('hnsw.ef_search', %s, true)", (str(effort),))
    conn.execute.assert_called_with(HNSW_TOP_K, (json.dumps(VECTOR), MODEL_NAME, k), prepare=False)
    assert results == [VectorPassage(*row) for row in conn.execute.return_value.fetchall.return_value]


def test_empty_results_and_failures_are_distinct():
    conn = MagicMock()
    conn.execute.return_value.fetchall.return_value = []
    embedder = Mock()
    embedder.embed_query.return_value = VECTOR
    assert retrieve_question_passages(conn, QUESTION, embedder=embedder) == []

    conn.execute.side_effect = RuntimeError("Store unavailable")
    with pytest.raises(RuntimeError, match="Store unavailable"):
        retrieve_question_passages(conn, QUESTION, embedder=embedder)

    conn.reset_mock()
    embedder.embed_query.side_effect = TimeoutError("Embedding timed out")
    with pytest.raises(TimeoutError):
        retrieve_question_passages(conn, QUESTION, embedder=embedder)
    conn.execute.assert_not_called()


@pytest.mark.parametrize(("question", "options"), [(" ", {}), (QUESTION, {"k": 0}), (QUESTION, {"k": 5, "ef_search": 4})])
def test_invalid_inputs_do_not_call_embedder(question, options):
    embedder = Mock()
    with pytest.raises(ValueError):
        retrieve_question_passages(Mock(), question, embedder=embedder, **options)
    embedder.embed_query.assert_not_called()
