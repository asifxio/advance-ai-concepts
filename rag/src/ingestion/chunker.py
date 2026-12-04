import hashlib
import re

from src.ingestion.models import Document, Chunk

def generate_chunk_id(
    document_id: str,
    section_path: list[str],
    content: str,
)->str:
    """
    Deterministic (Idempotent): Running the exact same text from the exact same document and section will always generate the exact same ID. This prevents duplicate entries when you re-index or update documents in a database.

    Context-Aware: Including document_id and section_path ensures that two identical paragraphs (such as a repeated disclaimer or boilerplate note) in different documents or different sections still get distinct IDs.

    Compact: Truncating the 64-character SHA-256 hash to 20 hex characters (80 bits of entropy) keeps database keys short and readable while keeping the risk of accidental hash collisions negligible for typical document collections.
    """

    identity = f"{document_id}|{'/'.join(section_path)}|{content}"

    digest = hashlib.sha256(identity.encode("utf-8")).hexdigest()

    return f"chunk_{digest[:20]}"


def split_into_sections(
    markdown: str,
    document_title: str,
)-> list[tuple[list[str], str]]:

    """
    Sample input:
    # User Guide
    Welcome to the app.

    ## Installation
    Run the setup script.

    ### Windows
    Use PowerShell.

    ## Troubleshooting
    Check the logs.
    """

    sections = []

    # heading_stack = [None, None, None, None, None, None]) to represent heading levels H1 through H6, then reads the Markdown line by line
    heading_stack = [None] * 6
    current_lines = []
    current_path = [document_title]
    inside_code = False

    def save_section():
        body = "\n".join(current_lines).strip()

        if body:
            sections.append((current_path.copy(), body))

    for line in markdown.splitlines():
        if line.strip().startswith(("```", "~~~")):
            inside_code = not inside_code
            current_lines.append(line)
            continue

        match = None if inside_code else re.match(r"^(#{1,6})\s+(.+)$", line)

        if match:
            save_section()
            current_lines.clear()

            level = len(match.group(1))
            heading = match.group(2).strip()

            heading_stack[level - 1] = heading

            for index in range(level, 6):
                heading_stack[index] = None

            headings = [
                item for item in heading_stack if item
            ]

            if headings and headings[0].casefold() == document_title.casefold():
                current_path = headings
            else:
                current_path = [document_title] + headings

        else:
            current_lines.append(line)

    save_section()


    """
    Sample output:
    [
        (["User Guide"], "Welcome to the app."),
        (["User Guide", "Installation"], "Run the setup script."),
        (["User Guide", "Installation", "Windows"], "Use PowerShell."),
        (["User Guide", "Troubleshooting"], "Check the logs."),
    ]
    """

    return sections


def split_into_blocks(text: str) -> list[str]:

    blocks = []
    current = []
    inside_code = False

    for line in text.splitlines():

        stripped = line.strip()

        if stripped.startswith(("```", "~~~")):
            inside_code = not inside_code

        if not stripped and not inside_code:
            if current:
                blocks.append("\n".join(current).strip())
                current = []
        else:
            current.append(line)

    if current:
        blocks.append("\n".join(current).strip())

    return blocks


def split_large_block(
    block: str,
    max_chars: int,
) -> list[str]:

    """
    max_chars = 30

    block:
        Plaintext
        Apple pie
        Banana bread
        12345678901234567890123456789012345
        Cherry tart
    """
    lines = block.splitlines()
    if (
        len(lines) >= 2
        and lines[0].strip().startswith(("```", "~~~"))
        and lines[-1].strip() in {"```", "~~~"}
    ):
        open_fence = lines[0].strip()
        close_fence = lines[-1].strip()
        inner_max = max_chars - len(open_fence) - len(close_fence) - 2
        if inner_max > 0:
            inner = "\n".join(lines[1:-1])
            return [
                f"{open_fence}\n{part}\n{close_fence}"
                for part in split_large_block(inner, inner_max)
            ]

    parts = []
    current = ""

    for line in block.splitlines():

        if len(line) > max_chars:
            if current:
                parts.append(current)
                current = ""

            for start in range(0, len(line), max_chars):
                parts.append(line[start:start + max_chars])

            continue

        candidate = f"{current}\n{line}".strip()

        if len(candidate) > max_chars and current:
            parts.append(current)
            current = line
        else:
            current = candidate

    if current:
        parts.append(current)


    """
    [
        "Apple pie\nBanana bread",
        "123456789012345678901234567890",
        "12345",
        "Cherry tart",
    ]
    """

    return parts


def create_chunks(
    document: Document,
    max_chars: int = 1800,
) -> list[Chunk]:

    sections = split_into_sections(
        document.content,
        document.title,
    )

    chunks = []

    for section_path, section_content in sections:

        heading_context = " > ".join(section_path)
        header_prefix = f"Section: {heading_context}\n\n"
        available_body_chars = max_chars - len(header_prefix)

        if available_body_chars <= 0:
            raise ValueError(
                f"max_chars ({max_chars}) is too small for section header ({len(header_prefix)} chars)."
            )

        blocks = split_into_blocks(section_content)
        current_blocks = []

        def save_chunk():
            if not current_blocks:
                return

            body = "\n\n".join(current_blocks)
            content = f"{header_prefix}{body}"

            chunk = Chunk(
                chunk_id=generate_chunk_id(
                    document.document_id,
                    section_path,
                    content,
                ),
                document_id=document.document_id,
                chunk_index=len(chunks),
                section_path=section_path,
                content=content,
                char_count=len(content),
            )

            chunks.append(chunk)

        for block in blocks:

            if len(block) > available_body_chars:
                save_chunk()
                current_blocks.clear()

                for part in split_large_block(
                    block,
                    available_body_chars,
                ):
                    current_blocks.append(part)
                    save_chunk()
                    current_blocks.clear()

                continue

            candidate = "\n\n".join(
                current_blocks + [block]
            )

            if len(candidate) > available_body_chars and current_blocks:
                save_chunk()
                current_blocks.clear()

            current_blocks.append(block)

        save_chunk()

    return chunks


"""
Input:
document = Document(
    document_id="doc_01",
    title="Release Notes",
    content=    # Release Notes
                Version 2.0 introduces faster indexing.

                ## Breaking Changes
                The old v1 endpoint is removed.

                Update all client URLs to /v2 before upgrading.,
)



Output:
[
    Chunk(
        chunk_id="Chunk_9a4f1b2c8d7e6f5a3b1c",
        document_id="doc_01",
        chunk_index=0,
        section_path=["Release Notes"],
        content="Section: Release Notes\n\nVersion 2.0 introduces faster indexing.",
        char_count=63,
    ),
    Chunk(
        chunk_id="Chunk_4e8d2c1a9f7b6e5d3c2a",
        document_id="doc_01",
        chunk_index=1,
        section_path=["Release Notes", "Breaking Changes"],
        content="Section: Release Notes > Breaking Changes\n\nThe old v1 endpoint is removed.",
        char_count=74,
    ),
    Chunk(
        chunk_id="Chunk_7b3e9f1d5a2c8e4b6d0f",
        document_id="doc_01",
        chunk_index=2,
        section_path=["Release Notes", "Breaking Changes"],
        content="Section: Release Notes > Breaking Changes\n\nUpdate all client URLs to /v2 before upgrading.",
        char_count=88,
    ),
]
"""