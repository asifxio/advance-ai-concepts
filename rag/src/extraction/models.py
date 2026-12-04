from typing import Literal
from pydantic import BaseModel, Field


EntityType = Literal[
    "Framework",
    "Library",
    "ProgrammingLanguage",
    "Package",
    "Module",
    "Class",
    "Function",
    "Concept",
]

RelationshipType = Literal[
    "USES",
    "DEPENDS_ON",
    "BUILT_ON",
    "WRITTEN_IN",
    "IMPORTS",
    "EXTENDS",
    "IMPLEMENTS",
    "CALLS",
    "PROVIDES",
    "CONFIGURED_WITH",
]


class ExtractedEntity(BaseModel):
    id: str = Field(
        description="Temporary ID unique within this extraction, e.g. e1"
    )

    name: str = Field(
        description="Entity name as it appears in the source"
    )

    canonical_name: str = Field(
        description="Normalized canonical name of the entity"
    )

    entity_type: EntityType

    description: str = Field(
        description="Short description supported by the source text"
    )


class ExtractedRelationship(BaseModel):
    source_entity_id: str
    target_entity_id: str

    relationship_type: RelationshipType

    evidence: str = Field(
        description="Exact supporting quotation from the input chunk"
    )

    confidence: float = Field(
        ge=0.0,
        le=1.0,
        description="Estimated confidence in this relationship"
    )


class ExtractionResult(BaseModel):
    entities: list[ExtractedEntity] = Field(default_factory=list)
    relationships: list[ExtractedRelationship] = Field(
        default_factory=list
    )