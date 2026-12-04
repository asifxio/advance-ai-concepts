import unittest

from src.ingestion.chunker import create_chunks, split_into_sections
from src.ingestion.models import Document
from src.ingestion.parser import parse_document


class IngestionTests(unittest.TestCase):
    def test_starlight_headings_asides_and_details_preserved(self):
        html = """
        <html><body><main>
          <div class="version-banner">Dev banner</div>
          <h1>Models</h1>
          <div class="sl-heading-wrapper">
            <h2 id="basic">Basic usage</h2>
            <a class="sl-anchor-link" href="#basic">Link</a>
          </div>
          <aside class="starlight-aside">
            <p class="starlight-aside__title">Note</p>
            <p>Important callout.</p>
          </aside>
          <details>
            <summary>Other versions</summary>
            <p>Legacy variant.</p>
          </details>
          <pre><code class="language-python"># comment should stay code\nx = 1</code></pre>
        </main></body></html>
        """
        doc = parse_document(html, "https://example.com/models/", "Pydantic")
        self.assertIn("## Basic usage", doc.content)
        self.assertIn("Important callout.", doc.content)
        self.assertNotIn("Dev banner", doc.content)
        self.assertNotIn("## Other versions", doc.content)
        self.assertIn("**Other versions**", doc.content)
        self.assertIn("```python\n# comment should stay code\nx = 1\n```", doc.content)

    def test_sections_ignore_code_comments_and_balance_large_code_fences(self):
        long_code = "\n".join(f"line_{i} = {i}" for i in range(40))
        md = (
            "# Models\n\n"
            "## Copy\n\n"
            "```python\n"
            "# not a heading\n"
            "x = 1\n"
            "```\n\n"
            "## Long Code\n\n"
            f"```python\n{long_code}\n```"
        )
        sections = split_into_sections(md, "Models")
        paths = [path for path, _ in sections]
        self.assertEqual(paths, [["Models", "Copy"], ["Models", "Long Code"]])

        doc = Document(
            document_id="doc_test",
            source_name="Test",
            source_url="https://example.com",
            title="Models",
            description=None,
            language="en",
            published_date=None,
            content=md,
            content_hash="abc",
        )
        chunks = create_chunks(doc, max_chars=250)
        self.assertGreater(len(chunks), 2)
        for chunk in chunks:
            self.assertEqual(chunk.content.count("```") % 2, 0, chunk.content)


if __name__ == "__main__":
    unittest.main()
