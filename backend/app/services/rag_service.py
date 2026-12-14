import re
from pathlib import Path
from functools import lru_cache

BASE_DIR = Path(__file__).resolve().parents[1]
DOCS_DIR = BASE_DIR / "knowledge_base"

STOPWORDS = {
    "the", "is", "are", "was", "were", "a", "an", "and", "or",
    "to", "of", "in", "on", "for", "with", "what", "how", "why",
    "when", "where", "my", "me", "i", "you", "your", "can", "do",
    "does", "it", "this", "that", "about", "please"
}


def tokenize(text: str) -> set:
    words = re.findall(r"\b[a-zA-Z0-9]+\b", text.lower())
    return {word for word in words if word not in STOPWORDS}


@lru_cache(maxsize=1)
def load_documents():
    documents = []

    for path in sorted(DOCS_DIR.glob("*.md")):
        content = path.read_text(encoding="utf-8")
        chunks = [
            chunk.strip()
            for chunk in content.split("\n\n")
            if chunk.strip()
        ]

        for chunk in chunks:
            documents.append({
                "text": chunk,
                "source": path.name,
                "words": tokenize(chunk)
            })

    return documents


def retrieve_documents(query: str, n_results: int = 4) -> str:
    documents = load_documents()

    if not documents:
        return ""

    query_words = tokenize(query)

    if not query_words:
        return "\n\n".join(
            doc["text"] for doc in documents[:n_results]
        )

    scored_documents = []

    for doc in documents:
        score = len(query_words.intersection(doc["words"]))

        if score > 0:
            scored_documents.append((score, doc["text"]))

    scored_documents.sort(key=lambda item: item[0], reverse=True)

    return "\n\n".join(
        text for score, text in scored_documents[:n_results]
    )
