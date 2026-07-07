from dataclasses import dataclass
from backend.models.text_model import embed_text, cosine_similarity

@dataclass
class SearchResult:
    score: float
    meta: dict

class VectorIndex:
    def __init__(self):
        self.items: list[tuple[object, dict]] = []

    def add(self, texts: list[str], metas: list[dict]):
        for text, meta in zip(texts, metas):
            self.items.append((embed_text(text), meta))

    def search(self, query: str, k: int = 10) -> list[dict]:
        qvec = embed_text(query)
        scored = []
        for vec, meta in self.items:
            scored.append(SearchResult(score=cosine_similarity(qvec, vec), meta=meta))
        scored.sort(key=lambda x: x.score, reverse=True)
        return [
            {**item.meta, 'score': round(item.score, 4)}
            for item in scored[:k]
            if item.score > 0
        ]
