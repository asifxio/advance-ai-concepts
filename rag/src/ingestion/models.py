from dataclasses import dataclass
from typing import Optional

@dataclass
class Document:
    document_id: str
    source_name: str
    source_url: str
    title: str
    description: Optional[str]
    language: Optional[str]
    published_date: Optional[str]
    content: str
    content_hash: str

@dataclass
class Chunk:
    chunk_id: str
    document_id: str
    chunk_index: int
    section_path: list[str]
    content: str
    char_count: int