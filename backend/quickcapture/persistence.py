# backend/quickcapture/persistence.py
"""SQLite Speicher fuer Quick Capture."""

from __future__ import annotations

import sqlite3
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path
from uuid import uuid4

from .classifier import CaptureCategory, ClassifiedCapture


@dataclass(frozen=True)
class CaptureRecord:
    """Persistierter Quick Capture Eintrag."""

    id: str
    text: str
    category: CaptureCategory
    target: str
    confidence: float
    reason: str
    created_at: str
    corrected_category: CaptureCategory | None = None
    reviewed_at: str | None = None


@dataclass(frozen=True)
class CaptureStats:
    """Kompakte lokale Quick Capture Statusdaten."""

    total: int
    corrected: int
    by_category: dict[CaptureCategory, int]
    latest: CaptureRecord | None


class QuickCaptureStore:
    """Speichert Quick Capture Eintraege lokal in SQLite."""

    def __init__(self, db_path: Path | str = "local_data/quickcapture.sqlite3") -> None:
        self.db_path = Path(db_path)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._init_db()

    def save(self, classified: ClassifiedCapture) -> CaptureRecord:
        """Speichert ein klassifiziertes Capture und gibt den Datensatz zurueck."""
        record = CaptureRecord(
            id=str(uuid4()),
            text=classified.text,
            category=classified.category,
            target=classified.target,
            confidence=classified.confidence,
            reason=classified.reason,
            created_at=datetime.now(UTC).isoformat(),
        )
        with self._connect() as connection:
            connection.execute(
                """
                INSERT INTO captures(id, text, category, target, confidence, reason, created_at, corrected_category)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    record.id,
                    record.text,
                    record.category.value,
                    record.target,
                    record.confidence,
                    record.reason,
                    record.created_at,
                    None,
                ),
            )
        return record

    def reclassify(self, capture_id: str, category: CaptureCategory) -> CaptureRecord:
        """Speichert eine manuelle Korrektur als Negative Sample Basis."""
        with self._connect() as connection:
            cursor = connection.execute(
                "UPDATE captures SET corrected_category = ? WHERE id = ?",
                (category.value, capture_id),
            )
            if cursor.rowcount == 0:
                raise KeyError(f"Quick Capture Eintrag nicht gefunden: {capture_id}")
        return self.get(capture_id)

    def get(self, capture_id: str) -> CaptureRecord:
        """Liest einen Capture Eintrag anhand seiner ID."""
        with self._connect() as connection:
            row = connection.execute(
                """
                SELECT id, text, category, target, confidence, reason, created_at, corrected_category, reviewed_at
                FROM captures
                WHERE id = ?
                """,
                (capture_id,),
            ).fetchone()
        if row is None:
            raise KeyError(f"Quick Capture Eintrag nicht gefunden: {capture_id}")
        return self._row_to_record(row)

    def list_recent(self, limit: int = 50) -> list[CaptureRecord]:
        """Liest die letzten Capture Eintraege."""
        safe_limit = max(1, min(limit, 500))
        with self._connect() as connection:
            rows = connection.execute(
                """
                SELECT id, text, category, target, confidence, reason, created_at, corrected_category
                , reviewed_at
                FROM captures
                ORDER BY created_at DESC
                LIMIT ?
                """,
                (safe_limit,),
            ).fetchall()
        return [self._row_to_record(row) for row in rows]

    def review_queue(self, limit: int = 20) -> list[CaptureRecord]:
        """Liest ungesichtete Captures fuer den lokalen Daily Review."""
        safe_limit = max(1, min(limit, 200))
        with self._connect() as connection:
            rows = connection.execute(
                """
                SELECT id, text, category, target, confidence, reason, created_at, corrected_category, reviewed_at
                FROM captures
                WHERE reviewed_at IS NULL
                ORDER BY created_at ASC
                LIMIT ?
                """,
                (safe_limit,),
            ).fetchall()
        return [self._row_to_record(row) for row in rows]

    def mark_reviewed(self, capture_id: str) -> CaptureRecord:
        """Markiert einen Capture lokal als gesichtet."""
        reviewed_at = datetime.now(UTC).isoformat()
        with self._connect() as connection:
            cursor = connection.execute(
                "UPDATE captures SET reviewed_at = ? WHERE id = ?",
                (reviewed_at, capture_id),
            )
            if cursor.rowcount == 0:
                raise KeyError(f"Quick Capture Eintrag nicht gefunden: {capture_id}")
        return self.get(capture_id)

    def stats(self) -> CaptureStats:
        """Liest kompakte lokale Statusdaten fuer UI, CLI oder Tray Feedback."""
        with self._connect() as connection:
            total = int(connection.execute("SELECT COUNT(*) FROM captures").fetchone()[0])
            corrected = int(
                connection.execute(
                    "SELECT COUNT(*) FROM captures WHERE corrected_category IS NOT NULL"
                ).fetchone()[0]
            )
            category_rows = connection.execute(
                """
                SELECT category, COUNT(*)
                FROM captures
                GROUP BY category
                """
            ).fetchall()
        recent = self.list_recent(limit=1)
        return CaptureStats(
            total=total,
            corrected=corrected,
            by_category={
                CaptureCategory(str(category)): int(count) for category, count in category_rows
            },
            latest=recent[0] if recent else None,
        )

    def _init_db(self) -> None:
        with self._connect() as connection:
            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS captures (
                    id TEXT PRIMARY KEY,
                    text TEXT NOT NULL,
                    category TEXT NOT NULL,
                    target TEXT NOT NULL,
                    confidence REAL NOT NULL,
                    reason TEXT NOT NULL,
                    created_at TEXT NOT NULL,
                    corrected_category TEXT,
                    reviewed_at TEXT
                )
                """
            )
            columns = {
                str(row[1]) for row in connection.execute("PRAGMA table_info(captures)").fetchall()
            }
            if "reviewed_at" not in columns:
                connection.execute("ALTER TABLE captures ADD COLUMN reviewed_at TEXT")
            connection.execute(
                "CREATE INDEX IF NOT EXISTS idx_captures_created_at ON captures(created_at)"
            )
            connection.execute(
                "CREATE INDEX IF NOT EXISTS idx_captures_category ON captures(category)"
            )
            connection.execute(
                "CREATE INDEX IF NOT EXISTS idx_captures_reviewed_at ON captures(reviewed_at)"
            )

    def _connect(self) -> sqlite3.Connection:
        return sqlite3.connect(self.db_path)

    def _row_to_record(self, row: tuple[object, ...]) -> CaptureRecord:
        return CaptureRecord(
            id=str(row[0]),
            text=str(row[1]),
            category=CaptureCategory(str(row[2])),
            target=str(row[3]),
            confidence=float(row[4]),
            reason=str(row[5]),
            created_at=str(row[6]),
            corrected_category=CaptureCategory(str(row[7])) if row[7] else None,
            reviewed_at=str(row[8]) if len(row) > 8 and row[8] else None,
        )
