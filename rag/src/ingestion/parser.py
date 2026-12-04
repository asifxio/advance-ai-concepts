import re
from urllib.parse import urljoin

import trafilatura
from bs4 import BeautifulSoup, Comment, NavigableString, Tag

from src.ingestion.models import Document

_SKIP_SELECTOR = (
    "nav, header, footer, button, svg, script, style, input, "
    "[role='navigation'], .headerlink, .sl-anchor-link, .version-banner"
)
_BLOCK_CONTAINERS = {"div", "section", "figure", "figcaption", "article", "main", "aside"}


def _code_language(pre: Tag, code_el: Tag) -> str:
    for el in (code_el, pre, pre.parent):
        if isinstance(el, Tag):
            for cls in el.get("class") or []:
                if cls.startswith("language-"):
                    return cls.removeprefix("language-")
    return ""


def _inline_code(text: str) -> str:
    fence = "``" if "`" in text else "`"
    return f"{fence}{text}{fence}" if fence == "`" else f"{fence} {text} {fence}"


def _render_children(node: Tag, base_url: str) -> str:
    return "".join(_render_node(child, base_url) for child in node.children)


def _render_list(node: Tag, base_url: str, ordered: bool, indent: int = 0) -> str:
    items = []
    idx = 1
    prefix_pad = "  " * indent
    for child in node.children:
        if not isinstance(child, Tag) or child.name != "li":
            continue
        parts = []
        nested = []
        for sub in child.children:
            if isinstance(sub, Tag) and sub.name in {"ul", "ol"}:
                nested.append(_render_list(sub, base_url, sub.name == "ol", indent + 1).strip("\n"))
            else:
                parts.append(_render_node(sub, base_url))
        text = re.sub(r"\n{2,}", " ", "".join(parts)).strip()
        bullet = f"{idx}." if ordered else "-"
        line = f"{prefix_pad}{bullet} {text}" if text else f"{prefix_pad}{bullet}"
        if nested:
            line = "\n".join([line, *nested])
        items.append(line)
        idx += 1
    if not items:
        return ""
    joined = "\n".join(items)
    return joined if indent > 0 else f"\n\n{joined}\n\n"


def _render_table(node: Tag, base_url: str) -> str:
    rows = []
    for tr in node.find_all("tr"):
        cells = [
            re.sub(r"\s+", " ", _render_children(cell, base_url)).strip().replace("|", "\\|")
            for cell in tr.find_all(["th", "td"], recursive=False)
        ]
        if cells:
            rows.append(cells)
    if not rows:
        return ""
    width = max(len(r) for r in rows)
    norm = [r + [""] * (width - len(r)) for r in rows]
    lines = ["| " + " | ".join(norm[0]) + " |", "| " + " | ".join(["---"] * width) + " |"]
    lines.extend("| " + " | ".join(r) + " |" for r in norm[1:])
    return "\n\n" + "\n".join(lines) + "\n\n"


def _render_node(node, base_url: str) -> str:
    if isinstance(node, Comment):
        return ""
    if isinstance(node, NavigableString):
        return re.sub(r"\s+", " ", str(node))
    if not isinstance(node, Tag):
        return ""

    name = node.name
    if name in {"h1", "h2", "h3", "h4", "h5", "h6"}:
        text = _render_children(node, base_url).rstrip("¶").strip()
        return f"\n\n{'#' * int(name[1])} {text}\n\n" if text else ""
    if name == "pre":
        code_el = node.find("code") or node
        raw = code_el.get_text().strip("\n")
        if not raw.strip():
            return ""
        lang = _code_language(node, code_el)
        fence = "~~~" if "```" in raw else "```"
        return f"\n\n{fence}{lang}\n{raw}\n{fence}\n\n"
    if name == "code":
        text = node.get_text()
        return _inline_code(text) if text else ""
    if name == "p":
        text = _render_children(node, base_url).strip()
        return f"\n\n{text}\n\n" if text else ""
    if name == "br":
        return "\n"
    if name == "hr":
        return "\n\n---\n\n"
    if name in {"strong", "b"}:
        text = _render_children(node, base_url).strip()
        return f"**{text}**" if text else ""
    if name in {"em", "i"}:
        text = _render_children(node, base_url).strip()
        return f"*{text}*" if text else ""
    if name == "a":
        text = _render_children(node, base_url).strip()
        href = (node.get("href") or "").strip()
        if not text:
            return ""
        return f"[{text}]({urljoin(base_url, href)})" if href else text
    if name in {"ul", "ol"}:
        return _render_list(node, base_url, ordered=(name == "ol"))
    if name == "blockquote":
        inner = _render_children(node, base_url).strip()
        if not inner:
            return ""
        quoted = "\n".join(f"> {line}" if line.strip() else ">" for line in inner.splitlines())
        return f"\n\n{quoted}\n\n"
    if name == "details":
        parts = []
        for child in node.children:
            if isinstance(child, Tag) and child.name == "summary":
                summary = _render_children(child, base_url).strip()
                if summary:
                    parts.append(f"\n\n**{summary}**\n\n")
            else:
                parts.append(_render_node(child, base_url))
        inner = "".join(parts).strip()
        return f"\n\n{inner}\n\n" if inner else ""
    if name == "table":
        return _render_table(node, base_url)
    if name in _BLOCK_CONTAINERS:
        inner = _render_children(node, base_url).strip()
        return f"\n\n{inner}\n\n" if inner else ""
    return _render_children(node, base_url)


def _extract_article_markdown(html: str, source_url: str) -> str | None:
    soup = BeautifulSoup(html, "html.parser")
    root = soup.find("article") or soup.find("main")
    if root is None:
        return None
    for tag in root.select(_SKIP_SELECTOR):
        tag.decompose()
    text = _render_node(root, source_url)
    text = re.sub(r"\n{3,}", "\n\n", text).strip()
    return text or None


def parse_document(
    html: str,
    source_url: str,
    source_name: str,
) -> Document:

    metadata = trafilatura.extract_metadata(
        html,
        default_url=source_url,
    )

    content = _extract_article_markdown(html, source_url)
    if not content:
        # shortcut: generic pages without <article>/<main> still rely on trafilatura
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

    raw_title = metadata.title if metadata and metadata.title else source_name
    title = raw_title.rstrip("¶").strip() or source_name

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
