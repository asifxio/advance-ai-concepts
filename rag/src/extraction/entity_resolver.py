from src.extraction.models import (
    ExtractedEntity,
    ResolvedEntity,
    ResolvedRelationship,
    RelationshipEvidence,
    ResolvedGraph,
)

from src.extraction.normalizer import (
    normalize_name,
    generate_id,
)


class EntityResolver:

    def __init__(self):

        self.entities: dict[str, ResolvedEntity] = {}
        self.relationships: dict[str, ResolvedRelationship] = {}

    def resolve_entity(
        self,
        entity: ExtractedEntity,
        chunk_id: str,
        source_name: str,
    ) -> str:

        canonical_name = normalize_name(
            entity.name,
            entity.entity_type,
        )

        namespace = ""

        # Scope software symbols to their source project
        # unless a qualified name is already available.
        if entity.entity_type in {
            "Class",
            "Function",
            "Module",
        }:
            if "." in canonical_name:
                namespace, canonical_name = canonical_name.rsplit(".", 1)
            else:
                namespace = source_name.casefold()

        entity_id = generate_id(
            "entity",
            entity.entity_type,
            namespace,
            canonical_name,
        )

        if entity_id not in self.entities:

            self.entities[entity_id] = ResolvedEntity(
                entity_id=entity_id,
                name=entity.name,
                canonical_name=canonical_name,
                entity_type=entity.entity_type,
                namespace=namespace,
            )

        resolved = self.entities[entity_id]

        if entity.name not in resolved.aliases:
            resolved.aliases.append(entity.name)

        if entity.description and entity.description not in resolved.descriptions:
            resolved.descriptions.append(entity.description)

        if chunk_id not in resolved.source_chunk_ids:
            resolved.source_chunk_ids.append(chunk_id)

        return entity_id

    def process_record(
        self,
        record: dict,
        source_name: str,
    ) -> None:

        if record.get("status") != "valid":
            return

        chunk_id = record["chunk_id"]
        document_id = record["document_id"]

        extraction = record["extraction"]

        local_to_global = {}

        # Resolve all entities first.
        for raw_entity in extraction["entities"]:

            entity = ExtractedEntity.model_validate(raw_entity)

            global_id = self.resolve_entity(
                entity=entity,
                chunk_id=chunk_id,
                source_name=source_name,
            )

            local_to_global[entity.id] = global_id

        # Remap relationships to persistent IDs.
        for relationship in extraction["relationships"]:

            source_id = local_to_global[relationship["source_entity_id"]]

            target_id = local_to_global[relationship["target_entity_id"]]

            if source_id == target_id:
                continue

            relationship_type = relationship["relationship_type"]

            relationship_id = generate_id(
                "rel",
                source_id,
                relationship_type,
                target_id,
            )

            if relationship_id not in self.relationships:

                self.relationships[relationship_id] = ResolvedRelationship(
                    relationship_id=relationship_id,
                    source_entity_id=source_id,
                    target_entity_id=target_id,
                    relationship_type=relationship_type,
                )

            resolved_relationship = self.relationships[relationship_id]

            evidence = RelationshipEvidence(
                chunk_id=chunk_id,
                document_id=document_id,
                evidence=relationship["evidence"],
                confidence=relationship["confidence"],
            )

            already_exists = any(
                item.chunk_id == evidence.chunk_id
                and item.evidence == evidence.evidence
                for item in resolved_relationship.evidence
            )

            if not already_exists:
                resolved_relationship.evidence.append(evidence)

    def get_graph(self) -> ResolvedGraph:

        return ResolvedGraph(
            entities=list(self.entities.values()),
            relationships=list(self.relationships.values()),
        )
