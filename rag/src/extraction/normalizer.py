import re
import hashlib
import json
import unicodedata

ALIASES = {
    ("Library", "pydantic library"): "pydantic",
    ("Library", "the pydantic library"): "pydantic",
    ("Framework", "fast api"): "fastapi",
    ("Framework", "fastapi framework"): "fastapi",
    ("Framework", "the fastapi framework"): "fastapi",
    ("Library", "sql alchemy"): "sqlalchemy",
}


def normalize_name(
    name: str,
    entity_type: str,
) -> str:

    name = unicodedata.normalize("NFKC", name)

    name = re.sub(r"\s+", " ", name).strip()

    # Python identifiers are case-sensitive.
    if entity_type in {
        "Class",
        "Function",
        "Module",
    }:
        return name

    name = name.casefold()

    return ALIASES.get(
        (entity_type, name),
        name,
    )


def generate_id(prefix: str, *parts: str) -> str:

    identity = json.dumps(
        parts,
        ensure_ascii=False,
    )

    digest = hashlib.sha256(identity.encode("utf-8")).hexdigest()

    return f"{prefix}_{digest[:24]}"
