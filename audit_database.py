"""Persistência SQLite local para transcrições, análises e trilha de auditoria."""

from __future__ import annotations

import hashlib
import json
import sqlite3
from collections.abc import Iterator
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

DEFAULT_DB_PATH = Path(__file__).resolve().parent / "data" / "auditoria.db"


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


class AuditDatabase:
    def __init__(self, path: Path | str = DEFAULT_DB_PATH):
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.initialize()

    @contextmanager
    def connect(self) -> Iterator[sqlite3.Connection]:
        connection = sqlite3.connect(self.path)
        connection.row_factory = sqlite3.Row
        connection.execute("PRAGMA foreign_keys = ON")
        try:
            yield connection
            connection.commit()
        except Exception:
            connection.rollback()
            raise
        finally:
            connection.close()

    def initialize(self) -> None:
        with self.connect() as connection:
            connection.executescript(
                """
                CREATE TABLE IF NOT EXISTS transcripts (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    file_hash TEXT NOT NULL UNIQUE,
                    filename TEXT NOT NULL,
                    raw_text TEXT NOT NULL,
                    masked_text TEXT NOT NULL,
                    metadata_json TEXT NOT NULL DEFAULT '{}',
                    notes TEXT NOT NULL DEFAULT '',
                    status TEXT NOT NULL DEFAULT 'received',
                    created_at TEXT NOT NULL,
                    updated_at TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS analyses (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    transcript_id INTEGER NOT NULL,
                    engine TEXT NOT NULL,
                    model TEXT,
                    status TEXT NOT NULL,
                    result_json TEXT NOT NULL DEFAULT '{}',
                    error_message TEXT NOT NULL DEFAULT '',
                    created_at TEXT NOT NULL,
                    updated_at TEXT NOT NULL,
                    FOREIGN KEY (transcript_id) REFERENCES transcripts(id) ON DELETE CASCADE
                );

                CREATE TABLE IF NOT EXISTS audit_events (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    entity_type TEXT NOT NULL,
                    entity_id INTEGER,
                    action TEXT NOT NULL,
                    details_json TEXT NOT NULL DEFAULT '{}',
                    created_at TEXT NOT NULL
                );

                CREATE INDEX IF NOT EXISTS idx_analyses_transcript
                    ON analyses(transcript_id, created_at DESC);
                CREATE INDEX IF NOT EXISTS idx_events_entity
                    ON audit_events(entity_type, entity_id, created_at DESC);
                """
            )

    @staticmethod
    def _json(value: Any) -> str:
        return json.dumps(value, ensure_ascii=False, default=str)

    @staticmethod
    def _row(row: sqlite3.Row | None) -> dict[str, Any] | None:
        return dict(row) if row else None

    def log_event(self, entity_type: str, entity_id: int | None, action: str, details: Any = None) -> None:
        with self.connect() as connection:
            connection.execute(
                "INSERT INTO audit_events(entity_type, entity_id, action, details_json, created_at) VALUES (?, ?, ?, ?, ?)",
                (entity_type, entity_id, action, self._json(details or {}), utc_now()),
            )

    def create_transcript(
        self,
        filename: str,
        raw_text: str,
        masked_text: str,
        metadata: dict[str, Any],
    ) -> tuple[int, bool]:
        file_hash = hashlib.sha256(raw_text.encode("utf-8", errors="ignore")).hexdigest()
        timestamp = utc_now()
        with self.connect() as connection:
            existing = connection.execute(
                "SELECT id FROM transcripts WHERE file_hash = ?", (file_hash,)
            ).fetchone()
            if existing:
                return int(existing["id"]), False
            cursor = connection.execute(
                """
                INSERT INTO transcripts(
                    file_hash, filename, raw_text, masked_text, metadata_json,
                    status, created_at, updated_at
                ) VALUES (?, ?, ?, ?, ?, 'received', ?, ?)
                """,
                (file_hash, filename, raw_text, masked_text, self._json(metadata), timestamp, timestamp),
            )
            transcript_id = int(cursor.lastrowid)
        self.log_event("transcript", transcript_id, "created", {"filename": filename})
        return transcript_id, True

    def list_transcripts(self, search: str = "", limit: int = 500) -> list[dict[str, Any]]:
        query = """
            SELECT t.id, t.filename, t.file_hash, t.status, t.notes,
                   t.created_at, t.updated_at, COUNT(a.id) AS analysis_count,
                   MAX(a.created_at) AS last_analysis_at
            FROM transcripts t
            LEFT JOIN analyses a ON a.transcript_id = t.id
        """
        params: list[Any] = []
        if search:
            query += " WHERE t.filename LIKE ? OR t.notes LIKE ? OR t.file_hash LIKE ?"
            term = f"%{search}%"
            params.extend([term, term, term])
        query += " GROUP BY t.id ORDER BY t.created_at DESC LIMIT ?"
        params.append(limit)
        with self.connect() as connection:
            return [dict(row) for row in connection.execute(query, params).fetchall()]

    def get_transcript(self, transcript_id: int) -> dict[str, Any] | None:
        with self.connect() as connection:
            row = connection.execute("SELECT * FROM transcripts WHERE id = ?", (transcript_id,)).fetchone()
        result = self._row(row)
        if result:
            result["metadata"] = json.loads(result.pop("metadata_json") or "{}")
        return result

    def update_transcript(self, transcript_id: int, filename: str, notes: str, status: str) -> bool:
        with self.connect() as connection:
            cursor = connection.execute(
                "UPDATE transcripts SET filename = ?, notes = ?, status = ?, updated_at = ? WHERE id = ?",
                (filename.strip(), notes.strip(), status, utc_now(), transcript_id),
            )
            changed = cursor.rowcount > 0
        if changed:
            self.log_event("transcript", transcript_id, "updated", {"filename": filename, "status": status})
        return changed

    def delete_transcript(self, transcript_id: int) -> bool:
        self.log_event("transcript", transcript_id, "delete_requested")
        with self.connect() as connection:
            cursor = connection.execute("DELETE FROM transcripts WHERE id = ?", (transcript_id,))
            return cursor.rowcount > 0

    def create_analysis(
        self,
        transcript_id: int,
        engine: str,
        model: str | None,
        status: str,
        result: Any,
        error_message: str = "",
    ) -> int:
        timestamp = utc_now()
        with self.connect() as connection:
            cursor = connection.execute(
                """
                INSERT INTO analyses(
                    transcript_id, engine, model, status, result_json,
                    error_message, created_at, updated_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (transcript_id, engine, model, status, self._json(result), error_message, timestamp, timestamp),
            )
            analysis_id = int(cursor.lastrowid)
            connection.execute(
                "UPDATE transcripts SET status = ?, updated_at = ? WHERE id = ?",
                ("analyzed" if status == "completed" else status, timestamp, transcript_id),
            )
        self.log_event("analysis", analysis_id, "created", {"transcript_id": transcript_id, "status": status})
        return analysis_id

    def list_analyses(self, transcript_id: int | None = None, limit: int = 500) -> list[dict[str, Any]]:
        query = """
            SELECT a.id, a.transcript_id, t.filename, a.engine, a.model,
                   a.status, a.error_message, a.created_at, a.updated_at
            FROM analyses a JOIN transcripts t ON t.id = a.transcript_id
        """
        params: list[Any] = []
        if transcript_id is not None:
            query += " WHERE a.transcript_id = ?"
            params.append(transcript_id)
        query += " ORDER BY a.created_at DESC LIMIT ?"
        params.append(limit)
        with self.connect() as connection:
            return [dict(row) for row in connection.execute(query, params).fetchall()]

    def get_analysis(self, analysis_id: int) -> dict[str, Any] | None:
        with self.connect() as connection:
            row = connection.execute("SELECT * FROM analyses WHERE id = ?", (analysis_id,)).fetchone()
        result = self._row(row)
        if result:
            result["result"] = json.loads(result.pop("result_json") or "{}")
        return result

    def delete_analysis(self, analysis_id: int) -> bool:
        self.log_event("analysis", analysis_id, "delete_requested")
        with self.connect() as connection:
            cursor = connection.execute("DELETE FROM analyses WHERE id = ?", (analysis_id,))
            return cursor.rowcount > 0

    def list_events(self, limit: int = 500) -> list[dict[str, Any]]:
        with self.connect() as connection:
            return [dict(row) for row in connection.execute(
                "SELECT * FROM audit_events ORDER BY created_at DESC LIMIT ?", (limit,)
            ).fetchall()]

    def stats(self) -> dict[str, int]:
        with self.connect() as connection:
            transcripts = connection.execute("SELECT COUNT(*) FROM transcripts").fetchone()[0]
            analyses = connection.execute("SELECT COUNT(*) FROM analyses").fetchone()[0]
            completed = connection.execute("SELECT COUNT(*) FROM analyses WHERE status = 'completed'").fetchone()[0]
            pending = connection.execute("SELECT COUNT(*) FROM transcripts WHERE status != 'analyzed'").fetchone()[0]
        return {
            "transcripts": int(transcripts),
            "analyses": int(analyses),
            "completed": int(completed),
            "pending": int(pending),
        }
