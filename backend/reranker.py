from sentence_transformers import CrossEncoder

RERANK_MODEL = "BAAI/bge-reranker-base"

_reranker = None


def _load() -> CrossEncoder:
    global _reranker
    if _reranker is None:
        _reranker = CrossEncoder(RERANK_MODEL)
    return _reranker


def rerank(query: str, candidates: list[dict], top_k: int = 3) -> list[dict]:
    if not candidates:
        return []

    reranker = _load()
    pairs = [[query, candidate["text"]] for candidate in candidates]
    scores = reranker.predict(pairs)

    ranked = sorted(zip(candidates, scores), key=lambda pair: pair[1], reverse=True)
    return [candidate for candidate, _ in ranked[:top_k]]
