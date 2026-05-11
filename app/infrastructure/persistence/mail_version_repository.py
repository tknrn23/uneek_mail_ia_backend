"""Repository SQLite des versions mail : chaque version est liée à user_id et conversation_id (message_id = id de la conversation)."""
import os
import sqlite3
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import List, Optional

from app.domain.repositories.mail_version_repository import MailVersionRepository


class MailVersionRepositoryImpl(MailVersionRepository):
    """Implémentation SQLite du repository des versions mail."""

    def __init__(self, db_path: str = "storage/mail_versions.db"):
        self.db_path = db_path
        Path(os.path.dirname(db_path)).mkdir(parents=True, exist_ok=True)
        self._init_db()

    def _init_db(self) -> None:
        with sqlite3.connect(self.db_path) as conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS mail_versions (
                    id TEXT PRIMARY KEY,
                    message_id TEXT NOT NULL,
                    user_id TEXT NOT NULL,
                    body TEXT NOT NULL,
                    source TEXT NOT NULL,
                    created_at TEXT NOT NULL
                )
                """
            )
            conn.execute(
                "CREATE INDEX IF NOT EXISTS idx_mail_versions_message_user ON mail_versions(message_id, user_id)"
            )
            conn.execute(
                "CREATE INDEX IF NOT EXISTS idx_mail_versions_created ON mail_versions(created_at DESC)"
            )
            conn.commit()

    def save_version(
        self,
        message_id: str,
        user_id: str,
        body: str,
        source: str,
    ) -> str:
        version_id = str(uuid.uuid4())
        created_at = datetime.now(timezone.utc).isoformat()
        with sqlite3.connect(self.db_path) as conn:
            conn.execute(
                """
                INSERT INTO mail_versions (id, message_id, user_id, body, source, created_at)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (version_id, message_id.strip(), user_id.strip(), body, source, created_at),
            )
            conn.commit()
        return version_id

    def get_version_by_id(self, version_id: str) -> Optional[dict]:
        with sqlite3.connect(self.db_path) as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.execute(
                "SELECT id, message_id, user_id, body, source, created_at FROM mail_versions WHERE id = ?",
                (version_id.strip(),),
            )
            row = cursor.fetchone()
        return dict(row) if row else None

    def get_versions_by_message_and_user(
        self,
        message_id: str,
        user_id: str,
        limit: Optional[int] = None,
    ) -> List[dict]:
        with sqlite3.connect(self.db_path) as conn:
            conn.row_factory = sqlite3.Row
            sql = """
                SELECT id, message_id, user_id, body, source, created_at
                FROM mail_versions
                WHERE message_id = ? AND user_id = ?
                ORDER BY created_at DESC
            """
            if limit is not None:
                sql += f" LIMIT {int(limit)}"
            cursor = conn.execute(sql, (message_id.strip(), user_id.strip()))
            rows = cursor.fetchall()
        return [dict(row) for row in rows]
