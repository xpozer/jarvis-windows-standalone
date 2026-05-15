from __future__ import annotations

import json
import math
import urllib.error
import urllib.request
from datetime import datetime, timezone
from typing import Any

from config import DATA_DIR, OLLAMA_BASE
from utils import log

EMBED_MODEL = "nomic-embed-text"
_DB_PATH = DATA_DIR / "jarvis_runtime.db"


def _now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def _connect():
    import sqlite3

    DATA_DIR.mkdir(exist_ok=True)
    conn = sqlite3.connect(_DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def _ensure_table() -> None:
    with _connect() as db:
        db.execute(
            """
            CREATE TABLE IF NOT EXISTS embeddings (
                id TEXT NOT NULL,
                source_type TEXT NOT NULL,
                text TEXT NOT NULL,
                vector_json TEXT NOT NULL,
                created_at TEXT NOT NULL,
                PRIMARY KEY (id, source_type)
            )
            """
        )


def embed(text: str) -> list[float] | None:
    url = OLLAMA_BASE.rstrip("/") + "/api/embeddings"
    payload = json.dumps({"model": EMBED_MODEL, "prompt": text}).encode()
    req = urllib.request.Request(url, data=payload, headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=10) as resp:
            data = json.loads(resp.read().decode())
        return data.get("embedding")
    except Exception as exc:
        log("WARN", "embeddings.embed_failed", error=str(exc))
        return None


def cosine_similarity(a: list[float], b: list[float]) -> float:
    dot = sum(x * y for x, y in zip(a, b))
    norm_a = math.sqrt(sum(x * x for x in a))
    norm_b = math.sqrt(sum(x * x for x in b))
    if norm_a == 0 or norm_b == 0:
        return 0.0
    return dot / (norm_a * norm_b)


def upsert(item_id: str, source_type: str, text: str, vector: list[float]) -> None:
    _ensure_table()
    with _connect() as db:
        db.execute(
            "INSERT OR REPLACE INTO embeddings (id, source_type, text, vector_json, created_at) VALUES (?, ?, ?, ?, ?)",
            (item_id, source_type, text, json.dumps(vector), _now_iso()),
        )


def search(
    query_text: str, limit: int = 10, source_types: list[str] | None = None
) -> list[dict[str, Any]]:
    query_vec = embed(query_text)
    if not query_vec:
        return []
    _ensure_table()
    with _connect() as db:
        if source_types:
            placeholders = ",".join("?" * len(source_types))
            rows = db.execute(
                f"SELECT id, source_type, text, vector_json FROM embeddings WHERE source_type IN ({placeholders})",
                source_types,
            ).fetchall()
        else:
            rows = db.execute(
                "SELECT id, source_type, text, vector_json FROM embeddings"
            ).fetchall()

    results = []
    for row in rows:
        try:
            vec = json.loads(row["vector_json"])
            score = cosine_similarity(query_vec, vec)
            results.append(
                {
                    "id": row["id"],
                    "source_type": row["source_type"],
                    "text": row["text"],
                    "score": round(score, 4),
                }
            )
        except Exception:
            continue

    results.sort(key=lambda x: x["score"], reverse=True)
    return results[:limit]


def check_model() -> bool:
    vec = embed("test")
    return vec is not None and len(vec) > 0
