"""Registre des source_id déjà indexés (déduplication par user_id + source_id)."""
import os
import sqlite3
from pathlib import Path


class IndexedRegistry:
    """Stockage SQLite : (user_id, source_id) pour éviter d'indexer deux fois le même contenu."""

    def __init__(self, db_path: str = "storage/indexed_sources.db"):
        self.db_path = db_path
        Path(os.path.dirname(db_path)).mkdir(parents=True, exist_ok=True)
        self._init_db()

    def _init_db(self) -> None:
        with sqlite3.connect(self.db_path) as conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS indexed_sources (
                    user_id TEXT NOT NULL,
                    source_id TEXT NOT NULL,
                    PRIMARY KEY (user_id, source_id)
                )
                """
            )
            conn.commit()

    def is_indexed(self, user_id: str, source_id: str) -> bool:
        with sqlite3.connect(self.db_path) as conn:
            row = conn.execute(
                "SELECT 1 FROM indexed_sources WHERE user_id = ? AND source_id = ?",
                (user_id, source_id),
            ).fetchone()
        return row is not None

    def mark_indexed(self, user_id: str, source_id: str) -> None:
        with sqlite3.connect(self.db_path) as conn:
            conn.execute(
                "INSERT OR IGNORE INTO indexed_sources (user_id, source_id) VALUES (?, ?)",
                (user_id, source_id),
            )
            conn.commit()
