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