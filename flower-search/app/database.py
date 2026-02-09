from __future__ import annotations

import sqlite3
from pathlib import Path
from typing import Iterable, Optional


def connect(db_path: Path) -> sqlite3.Connection:
    db_path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    return conn


def init_db(conn: sqlite3.Connection) -> None:
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS images (
            id INTEGER PRIMARY KEY,
            image_path TEXT NOT NULL UNIQUE,
            label TEXT,
            vector_id INTEGER UNIQUE
        )
        """
    )
    _ensure_column(conn, "images", "vector_id", "INTEGER UNIQUE")
    conn.commit()

def _ensure_column(conn: sqlite3.Connection, table: str, column: str, column_def: str) -> None:
    cursor = conn.execute(f"PRAGMA table_info({table})")
    columns = {row[1] for row in cursor.fetchall()}
    if column not in columns:
        conn.execute(f"ALTER TABLE {table} ADD COLUMN {column} {column_def}")


def insert_images(
    conn: sqlite3.Connection,
    rows: Iterable[tuple[str, Optional[str], int]],
) -> None:
    conn.executemany(
        "INSERT OR REPLACE INTO images (image_path, label, vector_id) VALUES (?, ?, ?)",
        rows,
    )
    conn.commit()


def fetch_by_ids(conn: sqlite3.Connection, ids: Iterable[int]) -> list[sqlite3.Row]:
    id_list = list(ids)
    if not id_list:
        return []
    placeholders = ",".join("?" for _ in id_list)
    query = f"SELECT id, image_path, label FROM images WHERE id IN ({placeholders})"
    cursor = conn.execute(query, id_list)
    return list(cursor.fetchall())


def fetch_all(conn: sqlite3.Connection) -> list[sqlite3.Row]:
    cursor = conn.execute("SELECT id, image_path, label, vector_id FROM images ORDER BY id")
    return list(cursor.fetchall())


def fetch_by_vector_ids(conn: sqlite3.Connection, vector_ids: Iterable[int]) -> list[sqlite3.Row]:
    id_list = list(vector_ids)
    if not id_list:
        return []
    placeholders = ",".join("?" for _ in id_list)
    query = f"SELECT id, image_path, label, vector_id FROM images WHERE vector_id IN ({placeholders})"
    cursor = conn.execute(query, id_list)
    return list(cursor.fetchall())
