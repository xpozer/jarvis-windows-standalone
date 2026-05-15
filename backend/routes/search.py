from __future__ import annotations

from fastapi import APIRouter

from services import embeddings

router = APIRouter(prefix="/search", tags=["search"])


@router.get("/")
def semantic_search(q: str = "", limit: int = 10):
    q = q.strip()
    if not q:
        return {"ok": False, "error": "Empty query", "results": []}
    results = embeddings.search(q, limit=min(limit, 50))
    return {"ok": True, "query": q, "count": len(results), "results": results}
