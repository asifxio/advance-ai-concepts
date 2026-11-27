import re


def clean_markdown(content: str) -> str:
    # Normalize line endings
    content = content.replace("\r\n", "\n")
    content = content.replace("\r", "\n")

    # Remove trailing whitespace from lines
    lines = [line.rstrip() for line in content.split("\n")]

    content = "\n".join(lines)

    # Collapse excessive blank lines
    content = re.sub(r"\n{3,}", "\n\n", content)

    return content.strip()