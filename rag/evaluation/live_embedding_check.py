from dotenv import load_dotenv
from langchain_google_genai import GoogleGenerativeAIEmbeddings

from evaluation.evaluate_exact_retrieval import load_evaluation, rank_corpus
from rag.vector_index import MODEL_NAME, connect
from rag.vector_retrieval import retrieve_question_passages

load_dotenv()
cases, _, corpus_ids = load_evaluation()
case = cases[0]
print("Question sent to Google:", case["question"])

class RecordingEmbedder:
    def __init__(self):
        self.model = GoogleGenerativeAIEmbeddings(model=MODEL_NAME)

    def embed_query(self, question, **kwargs):
        self.vector = self.model.embed_query(question, **kwargs)
        return self.vector

embedder = RecordingEmbedder()
with connect() as conn:
    with conn.transaction(force_rollback=True):
        conn.execute("SET TRANSACTION READ ONLY")
        hits = retrieve_question_passages(conn, case["question"], embedder=embedder)
        hnsw = [hit.chunk_id for hit in hits]
        exact = rank_corpus(conn, embedder.vector, corpus_ids)[:5]

print("HNSW top five: ", hnsw)
print("Exact top five:", exact)
print("Labeled hits:  ", sorted(set(hnsw) & set(case["relevant_chunk_ids"])))
print("Same ranking:  ", hnsw == exact)