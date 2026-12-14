import os
from pathlib import Path
from functools import lru_cache
import chromadb
from sentence_transformers import SentenceTransformer

BASE_DIR = Path(__file__).resolve().parents[1]
DOCS_DIR = BASE_DIR / "knowledge_base"

class LocalEmbeddingFunction:
    """Local sentence-transformer embeddings; no external embedding API."""
    def __init__(self):
        self.model = SentenceTransformer(
            os.getenv("LOCAL_EMBEDDING_MODEL", "sentence-transformers/all-MiniLM-L6-v2")
        )

    def __call__(self, input):
        vectors = self.model.encode(input, normalize_embeddings=True)
        return vectors.tolist()

    @staticmethod
    def name():
        return "local-all-minilm-l6-v2"

@lru_cache(maxsize=1)
def get_embedder():
    return LocalEmbeddingFunction()

@lru_cache(maxsize=1)
def get_collection():
    persist_dir = os.getenv("CHROMA_PERSIST_DIRECTORY", "./chroma_data")
    Path(persist_dir).mkdir(parents=True, exist_ok=True)
    client = chromadb.PersistentClient(path=persist_dir)
    collection = client.get_or_create_collection(
        name="payment_knowledge",
        metadata={"hnsw:space": "cosine"},
    )
    if collection.count() == 0:
        docs, ids, metas = [], [], []
        for path in sorted(DOCS_DIR.glob("*.md")):
            text = path.read_text(encoding="utf-8")
            chunks = [chunk.strip() for chunk in text.split("\n\n") if chunk.strip()]
            for index, chunk in enumerate(chunks):
                docs.append(chunk)
                ids.append(f"{path.stem}-{index}")
                metas.append({"source": path.name})
        if docs:
            embedder = get_embedder()
            vectors = embedder(docs)
            collection.add(ids=ids, documents=docs, metadatas=metas, embeddings=vectors)
    return collection

def retrieve_documents(query: str, n_results: int = 4) -> str:
    collection = get_collection()
    if collection.count() == 0:
        return ""
    embedder = get_embedder()
    vector = embedder([query])[0]
    result = collection.query(query_embeddings=[vector], n_results=min(n_results, collection.count()))
    documents = result.get("documents", [[]])[0]
    return "\n\n".join(documents)
