import os

from dotenv import load_dotenv
from langchain.chat_models import init_chat_model

from src.extraction.models import ExtractionResult

load_dotenv()


def get_model_config() -> dict:
    """Return the selected provider and model."""

    provider = os.getenv("LLM_PROVIDER")
    model_name = os.getenv("LLM_MODEL")

    return {
        "configurable": {
            "model": model_name,
            "model_provider": provider,
        }
    }


def create_extraction_model(schema=ExtractionResult, *, max_retries: int = 2):
    """
    Create a configurable LangChain chat model
    with structured ExtractionResult output.
    """
    model = init_chat_model(
        temperature=0,
        max_retries=max_retries,
    )

    structured_model = model.with_structured_output(
        schema,
        method="json_schema",
    )

    return structured_model
