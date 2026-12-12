import json
from collections import defaultdict

from pydantic import BaseModel

from src.extraction.models import ExtractionResult
from langchain_core.prompts import ChatPromptTemplate

from src.extraction.model_factory import (
    create_extraction_model,
    get_model_config,
)
from src.extraction.prompts import (
    SYSTEM_PROMPT,
    HUMAN_PROMPT,
)
from src.extraction.validator import validate_extraction


def create_extraction_chain():
    prompt = ChatPromptTemplate.from_messages([
        ("system", SYSTEM_PROMPT),
        ("human", HUMAN_PROMPT),
    ])

    model = create_extraction_model()

    return prompt | model


def extract_chunk(
    chunk: dict,
    source_name: str,
    chain,
) -> dict:

    section_path = " > ".join(chunk.get("section_path", []))

    # Invoke the LangChain chain
    result = chain.invoke(
        {
            "source_name": source_name,
            "section_path": section_path,
            "chunk_text": chunk["content"]
        },
        config = get_model_config(),
    )

    # Validate the extracted result against the original text
    errors = validate_extraction(
        result=result,
        source_text=chunk["content"],
    )

    return {
        "chunk_id": chunk["chunk_id"],
        "document_id": chunk["document_id"],
        "extraction": result.model_dump(),
        "validation": {
            "is_valid": len(errors) == 0,
            "errors": errors,
        },
    }

class ChunkExtraction(BaseModel):
    chunk_id: str
    extraction: ExtractionResult


class BatchExtraction(BaseModel):
    results: list[ChunkExtraction]


def create_batch_extraction_chain():
    instructions = SYSTEM_PROMPT.replace(
        "the supplied documentation chunk.", "each supplied documentation chunk."
    )
    prompt = ChatPromptTemplate.from_messages([
        ("system", instructions + """
Process each chunk independently. Use only its own text for evidence.
Return exactly one result per input chunk, copying its chunk_id exactly.
Keep entity IDs local to that chunk. Return empty lists if it has no facts.
Use any supplied validation feedback to correct the result.
"""),
        ("human", "Source: {source_name}\nChunks (JSON):\n{chunks_json}"),
    ])
    return prompt | create_extraction_model(BatchExtraction, max_retries=0)


def extract_batch(chunks, source_name, chain, feedback=None):
    """Send one request and validate each result against its original chunk."""
    inputs = []
    for chunk in chunks:
        item = {
            "chunk_id": chunk["chunk_id"],
            "section_path": chunk.get("section_path", []),
            "content": chunk["content"],
        }
        if feedback and chunk["chunk_id"] in feedback:
            item["validation_feedback"] = feedback[chunk["chunk_id"]]
        inputs.append(item)

    response = chain.invoke(
        {"source_name": source_name, "chunks_json": json.dumps(inputs, ensure_ascii=False)},
        config=get_model_config(),
    )
    matches = defaultdict(list)
    for result in response.results:
        matches[result.chunk_id].append(result.extraction)

    records = []
    for chunk in chunks:
        chunk_id = chunk["chunk_id"]
        candidates = matches[chunk_id]
        if len(candidates) == 1:
            extraction = candidates[0]
            errors = validate_extraction(result=extraction, source_text=chunk["content"])
        else:
            extraction = ExtractionResult()
            errors = [f"Expected one result for {chunk_id}, got {len(candidates)}."]
        records.append({
            "chunk_id": chunk_id,
            "document_id": chunk["document_id"],
            "extraction": extraction.model_dump(),
            "validation": {"is_valid": not errors, "errors": errors},
            "status": "invalid" if errors else "valid",
        })
    return records
