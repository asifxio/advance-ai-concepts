import trafilatura

from src.ingestion.models import Document

def parse_document(
    html: str,
    source_url: str,
    source_name: str
)->Document :

    metadata = trafilatura.extract_metadata(
        html,
        default_url=source_url
    )

    content = trafilatura.extract(
        html,
        url=source_url,
        output_format="markdown",
        include_comments=False,
        include_tables=True,
        include_links=True,
        include_images=False,
        favor_precision=True,
    )

    if not content or not content.strip():
        raise ValueError(f"Could not extract documentation from {source_url}")

    title = (metadata.title if metadata and metadata.title else source_name)

    return Document(
        document_id="",  # Assigned by the pipeline
        source_name=source_name,
        source_url=source_url,
        title=title,
        description=(
            metadata.description if metadata else None
        ),
        language=(
            metadata.language if metadata else None
        ),
        published_date=(
            metadata.date if metadata else None
        ),
        content=content,
        content_hash="",  # Assigned after cleaning
    )