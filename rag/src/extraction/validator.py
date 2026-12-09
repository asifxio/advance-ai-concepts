import re

from src.extraction.models import ExtractionResult

"""
{
  "entities": [
    {
      "id": "e1",
      "name": "FastAPI",
      "canonical_name": "fastapi",
      "entity_type": "Framework",
      "description": "Python web framework"
    },
    {
      "id": "e2",
      "name": "Pydantic",
      "canonical_name": "pydantic",
      "entity_type": "Library",
      "description": "Data validation library"
    }
  ],
  "relationships": [
    {
      "source_entity_id": "e1",
      "target_entity_id": "e2",
      "relationship_type": "USES",
      "evidence": "FastAPI uses Pydantic for data validation.",
      "confidence": 0.96
    }
  ]
}
"""


def normalize_text(text: str) -> str:
    return re.sub(r"\s+", " ", text).strip()


def validate_extraction(
    result: ExtractionResult,
    source_text: str,
) -> list[str]:

    errors = []

    # 1. Check duplicate entity IDs
    entity_ids = [entity.id for entity in result.entities]

    if len(entity_ids) != len(set(entity_ids)):
        errors.append("Duplicate entity IDs found.")

    # 2. Check duplicate entity names
    names = [entity.canonical_name.casefold() for entity in result.entities]

    if len(names) != len(set(names)):
        errors.append("Duplicate canonical entity names found.")

    valid_ids = set(entity_ids)

    # 3. Check relationship references
    for relationship in result.relationships:

        if relationship.source_entity_id not in valid_ids:
            errors.append(f"Unknown source entity: " f"{relationship.source_entity_id}")

        if relationship.target_entity_id not in valid_ids:
            errors.append(f"Unknown target entity: " f"{relationship.target_entity_id}")

        # 4. Check evidence against the original chunk
        evidence = normalize_text(relationship.evidence)
        original = normalize_text(source_text)

        if not evidence or evidence not in original:
            errors.append(f"Missing or unsupported evidence: {evidence}")

        # 5. Check self-referencing relationships
        if relationship.source_entity_id == relationship.target_entity_id:
            errors.append("Self-referencing relationship detected.")

    return errors
