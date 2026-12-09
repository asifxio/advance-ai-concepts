from src.extraction.entity_resolver import EntityResolver
from src.extraction.models import ExtractedEntity


def test_entity_aliases_are_merged():

    resolver = EntityResolver()

    names = [
        "Pydantic",
        "pydantic",
        "Pydantic library",
    ]

    ids = []

    for index, name in enumerate(names):

        entity = ExtractedEntity(
            id="e1",
            name=name,
            canonical_name=name,
            entity_type="Library",
            description="Data validation library",
        )

        entity_id = resolver.resolve_entity(
            entity=entity,
            chunk_id=f"chunk_{index}",
            source_name="Pydantic",
        )

        ids.append(entity_id)

    assert len(set(ids)) == 1

    assert len(resolver.entities) == 1

    resolved = resolver.entities[ids[0]]

    assert len(resolved.aliases) == 3

    assert len(resolved.source_chunk_ids) == 3


def test_different_namespaces_are_not_merged():

    resolver = EntityResolver()

    entity = ExtractedEntity(
        id="e1",
        name="Client",
        canonical_name="Client",
        entity_type="Class",
        description="A client class",
    )

    httpx_id = resolver.resolve_entity(
        entity,
        "chunk_1",
        "HTTPX",
    )

    openai_id = resolver.resolve_entity(
        entity,
        "chunk_2",
        "OpenAI",
    )

    assert httpx_id != openai_id

    assert len(resolver.entities) == 2