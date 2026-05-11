"""Base de contacts SQLite avec déduplication par user_id + email ou user_id + nom + prénom."""
import os
import sqlite3
import uuid
from pathlib import Path
from typing import Optional

from app.interface.api.dto.contact_dto import ContactExtraction, ContactSaved


def _norm(s: Optional[str]) -> str:
    return (s or "").strip().lower()


def _norm_optional(s: Optional[str]) -> Optional[str]:
    if s is None or not str(s).strip():
        return None
    return str(s).strip()


class ContactRepository:
    """Stockage des contacts par user_id avec déduplication : email (prioritaire) ou nom+prenom."""

    def __init__(self, db_path: str = "storage/contacts.db"):
        self.db_path = db_path
        Path(os.path.dirname(db_path)).mkdir(parents=True, exist_ok=True)
        self._init_db()

    def _init_db(self) -> None:
        with sqlite3.connect(self.db_path) as conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS contacts (
                    id TEXT PRIMARY KEY,
                    user_id TEXT NOT NULL,
                    nom TEXT,
                    prenom TEXT,
                    adresse TEXT,
                    email TEXT,
                    telephone TEXT,
                    fonction TEXT,
                    entreprise TEXT,
                    created_at TEXT NOT NULL,
                    updated_at TEXT
                )
                """
            )
            conn.execute(
                "CREATE INDEX IF NOT EXISTS idx_contacts_user_email ON contacts(user_id, email)"
            )
            conn.execute(
                "CREATE INDEX IF NOT EXISTS idx_contacts_user_nom_prenom ON contacts(user_id, nom, prenom)"
            )
            conn.commit()

    def _find_existing_id(
        self, conn: sqlite3.Connection, user_id: str, c: ContactExtraction
    ) -> Optional[str]:
        email_norm = _norm(c.email) if c.email else None
        if email_norm:
            row = conn.execute(
                """
                SELECT id FROM contacts
                WHERE user_id = ? AND LOWER(TRIM(COALESCE(email, ''))) = ?
                AND COALESCE(TRIM(email), '') != ''
                LIMIT 1
                """,
                (user_id, email_norm),
            ).fetchone()
            if row:
                return row[0]
        nom_norm = _norm(c.nom)
        prenom_norm = _norm(c.prenom)
        if nom_norm or prenom_norm:
            row = conn.execute(
                """
                SELECT id FROM contacts
                WHERE user_id = ?
                AND LOWER(TRIM(COALESCE(nom, ''))) = ?
                AND LOWER(TRIM(COALESCE(prenom, ''))) = ?
                AND (email IS NULL OR TRIM(COALESCE(email, '')) = '')
                LIMIT 1
                """,
                (user_id, nom_norm, prenom_norm),
            ).fetchone()
            if row:
                return row[0]
        # Also match by email-only when existing row has email and we have email
        if email_norm:
            row = conn.execute(
                "SELECT id FROM contacts WHERE user_id = ? AND LOWER(TRIM(COALESCE(email, ''))) = ? LIMIT 1",
                (user_id, email_norm),
            ).fetchone()
            if row:
                return row[0]
        return None

    def upsert(self, user_id: str, contact: ContactExtraction) -> ContactSaved:
        """Insère ou met à jour un contact (déduplication par email ou nom+prenom)."""
        from datetime import datetime

        now = datetime.utcnow().isoformat() + "Z"
        with sqlite3.connect(self.db_path) as conn:
            existing_id = self._find_existing_id(conn, user_id, contact)
            if existing_id:
                # Merge: only overwrite with non-empty values from incoming contact
                row_old = conn.execute(
                    "SELECT nom, prenom, adresse, email, telephone, fonction, entreprise FROM contacts WHERE id = ?",
                    (existing_id,),
                ).fetchone()
                def merge(old: Optional[str], new: Optional[str]) -> Optional[str]:
                    v = _norm_optional(new)
                    return v if v else (old if old else None)
                nom = merge(row_old[0], contact.nom) if row_old else _norm_optional(contact.nom)
                prenom = merge(row_old[1], contact.prenom) if row_old else _norm_optional(contact.prenom)
                adresse = merge(row_old[2], contact.adresse) if row_old else _norm_optional(contact.adresse)
                email = merge(row_old[3], contact.email) if row_old else _norm_optional(contact.email)
                telephone = merge(row_old[4], contact.telephone) if row_old else _norm_optional(contact.telephone)
                fonction = merge(row_old[5], contact.fonction) if row_old else _norm_optional(contact.fonction)
                entreprise = merge(row_old[6], contact.entreprise) if row_old else _norm_optional(contact.entreprise)
                conn.execute(
                    """
                    UPDATE contacts SET
                        nom = ?, prenom = ?, adresse = ?, email = ?, telephone = ?,
                        fonction = ?, entreprise = ?, updated_at = ?
                    WHERE id = ?
                    """,
                    (nom, prenom, adresse, email, telephone, fonction, entreprise, now, existing_id),
                )
                conn.commit()
                row = conn.execute(
                    "SELECT id, user_id, nom, prenom, adresse, email, telephone, fonction, entreprise, created_at, updated_at FROM contacts WHERE id = ?",
                    (existing_id,),
                ).fetchone()
            else:
                uid = str(uuid.uuid4())
                conn.execute(
                    """
                    INSERT INTO contacts (id, user_id, nom, prenom, adresse, email, telephone, fonction, entreprise, created_at, updated_at)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        uid,
                        user_id,
                        _norm_optional(contact.nom),
                        _norm_optional(contact.prenom),
                        _norm_optional(contact.adresse),
                        _norm_optional(contact.email),
                        _norm_optional(contact.telephone),
                        _norm_optional(contact.fonction),
                        _norm_optional(contact.entreprise),
                        now,
                        now,
                    ),
                )
                conn.commit()
                row = conn.execute(
                    "SELECT id, user_id, nom, prenom, adresse, email, telephone, fonction, entreprise, created_at, updated_at FROM contacts WHERE id = ?",
                    (uid,),
                ).fetchone()
            return self._row_to_saved(row)
        raise RuntimeError("Unexpected")

    def _row_to_saved(self, row: tuple) -> ContactSaved:
        return ContactSaved(
            id=row[0],
            user_id=row[1],
            nom=row[2],
            prenom=row[3],
            adresse=row[4],
            email=row[5],
            telephone=row[6],
            fonction=row[7],
            entreprise=row[8],
            created_at=row[9],
            updated_at=row[10] if len(row) > 10 else None,
        )

    def list_by_user(self, user_id: str) -> list[ContactSaved]:
        """Liste tous les contacts d'un utilisateur (sans doublons)."""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.execute(
                """
                SELECT id, user_id, nom, prenom, adresse, email, telephone, fonction, entreprise, created_at, updated_at
                FROM contacts WHERE user_id = ? ORDER BY created_at DESC
                """,
                (user_id,),
            )
            return [self._row_to_saved(r) for r in cursor.fetchall()]
