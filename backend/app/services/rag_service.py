import os
from pathlib import Path
from openai import OpenAI


class RAGService:
    """Small document RAG implementation using OpenAI embeddings and Chroma persistent storage."""
    def __init__(self):
        self.client = OpenAI(api_key=os.environ["OPENAI_API_KEY"])
        import chromadb
        store = os.getenv("CHROMA_PERSIST_DIRECTORY", "./chroma_data")
        Path(store).mkdir(parents=True, exist_ok=True)
        self.collection = chromadb.PersistentClient(path=store).get_or_create_collection("payment_knowledge")

    def retrieve(self, question, limit=4):
        docs_dir = Path(__file__).resolve().parents[1] / "knowledge_base"
        docs = sorted(docs_dir.glob("*.md"))
        if not docs:
            return []
        # Refresh small knowledge base deterministically; IDs are stable by filename + chunk index.
        existing = set(self.collection.get(include=[]).get("ids", []))
        ids, texts, metas = [], [], []
        for file in docs:
            content = file.read_text(encoding="utf-8")
            chunks = [content[i:i+1000] for i in range(0, len(content), 850)]
            for i, chunk in enumerate(chunks):
                doc_id = f"{file.name}-{i}"
                ids.append(doc_id); texts.append(chunk); metas.append({"source": file.name})
        if ids:
            embeddings = self.client.embeddings.create(model="text-embedding-3-small", input=texts).data
            self.collection.upsert(ids=ids, documents=texts, metadatas=metas,
                                   embeddings=[x.embedding for x in embeddings])
        query_embedding = self.client.embeddings.create(model="text-embedding-3-small", input=[question]).data[0].embedding
        result = self.collection.query(query_embeddings=[query_embedding], n_results=min(limit, max(1, self.collection.count())))
        return [{"text": doc, "source": meta.get("source", "unknown")}
                for docs, metas in zip(result.get("documents", []), result.get("metadatas", []))
                for doc, meta in zip(docs, metas)]
