import json
from math import hypot
from pathlib import Path

from dotenv import load_dotenv
from langchain_google_genai import GoogleGenerativeAIEmbeddings

load_dotenv(".env")
chunk_id = "chunk_386246ac5358b86f793f"
path = Path("data/chunks/doc_7a3038a8184f6c10.jsonl")

with path.open(encoding="utf-8") as file:
    chunks = (json.loads(line) for line in file)
    chunk = next(chunk for chunk in chunks if chunk["chunk_id"] == chunk_id)

model = GoogleGenerativeAIEmbeddings(model="gemini-embedding-001")
[vector] = model.embed_documents(
    [chunk["content"]],
    task_type="RETRIEVAL_DOCUMENT",
    output_dimensionality=768,
)

print("Chunk ID:", chunk["chunk_id"])
print("Passage characters:", len(chunk["content"]))
print("Vector dimension:", len(vector))
print("First five values:", vector[:5])



questions = [
    "What handles validation when I construct a Pydantic model?",
    "How do I bake a loaf of sourdough bread?",
]

for question in questions:
    query_vector = model.embed_query(
        question,
        task_type="RETRIEVAL_QUERY",
        output_dimensionality=len(vector),
    )

    dot_product = sum(
        passage_value * query_value
        for passage_value, query_value in zip(vector, query_vector, strict=True)
    )
    similarity = dot_product / (hypot(*vector) * hypot(*query_vector))

    print(f"{similarity:.4f}  {question}")