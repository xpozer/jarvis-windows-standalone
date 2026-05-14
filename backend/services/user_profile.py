from __future__ import annotations

from typing import Any
from services.runtime.db import connect, now_iso

# Table: user_profile (id TEXT PK, key TEXT UNIQUE, value TEXT, updated_at TEXT)
# Key-value store. Well-known keys: name, display_name, timezone, language, work_start, work_end, preferences_json


def _init() -> None:
    with connect() as db:
        db.executescript("""
            CREATE TABLE IF NOT EXISTS user_profile (
              id TEXT PRIMARY KEY,
              key TEXT NOT NULL UNIQUE,
              value TEXT NOT NULL,
              updated_at TEXT NOT NULL
            );
        """)


def get_all() -> dict[str, str]:
    _init()
    with connect() as db:
        rows = db.execute("SELECT key, value FROM user_profile ORDER BY key").fetchall()
    return {row["key"]: row["value"] for row in rows}


def get(key: str, default: str | None = None) -> str | None:
    _init()
    with connect() as db:
        row = db.execute("SELECT value FROM user_profile WHERE key=?", (key,)).fetchone()
    return row["value"] if row else default


def set(key: str, value: str) -> dict[str, str]:  # noqa: A001
    _init()
    key = key.strip().lower().replace(" ", "_")
    if not key:
        raise ValueError("key darf nicht leer sein")
    with connect() as db:
        db.execute(
            "INSERT INTO user_profile(id,key,value,updated_at) VALUES(?,?,?,?) "
            "ON CONFLICT(key) DO UPDATE SET value=excluded.value, updated_at=excluded.updated_at",
            (f"up_{key}", key, str(value), now_iso()),
        )
    return {"key": key, "value": str(value)}


def set_many(fields: dict[str, str]) -> dict[str, str]:
    for key, value in fields.items():
        set(key, value)
    return get_all()


def delete(key: str) -> bool:
    _init()
    with connect() as db:
        result = db.execute("DELETE FROM user_profile WHERE key=?", (key.strip().lower(),))
    return result.rowcount > 0


def reset() -> None:
    _init()
    with connect() as db:
        db.execute("DELETE FROM user_profile")


def as_context_string() -> str:
    """Return a compact summary string for injection into system prompts."""
    profile = get_all()
    if not profile:
        return ""
    lines = []
    name = profile.get("name") or profile.get("display_name")
    if name:
        lines.append(f"Nutzer: {name}")
    if profile.get("language"):
        lines.append(f"Sprache: {profile['language']}")
    if profile.get("timezone"):
        lines.append(f"Zeitzone: {profile['timezone']}")
    if profile.get("work_start") and profile.get("work_end"):
        lines.append(f"Arbeitszeiten: {profile['work_start']} – {profile['work_end']}")
    for key, value in profile.items():
        if key not in {"name", "display_name", "language", "timezone", "work_start", "work_end"}:
            lines.append(f"{key}: {value}")
    return "Nutzerprofil:\n" + "\n".join(f"  {line}" for line in lines)
