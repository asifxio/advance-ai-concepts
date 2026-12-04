import httpx
from dataclasses import dataclass

@dataclass
class FetchResult:
    html: str
    final_url: str


def fetch_page(url: str)-> FetchResult:
    headers = {
        "User-Agent": "KnowledgeGraphRAG/1.0 (documentation research)"
    }

    response = httpx.get(
        url,
        headers=headers,
        follow_redirects=True,
        timeout=30.0,
    )

    response.raise_for_status()
    content_type = response.headers.get("content-type", "")

    if "text/html" not in content_type.lower():
        raise ValueError(f"Expected HTML but received: {content_type}")

    return FetchResult(
        html=response.text,
        final_url=str(response.url),
    )