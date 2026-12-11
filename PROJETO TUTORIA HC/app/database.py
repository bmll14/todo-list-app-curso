"""Gerenciamento de conexão e schema SQLite para a POC de triagem."""

from contextlib import contextmanager
import os
from pathlib import Path
import sqlite3
from typing import Iterator

DEFAULT_DB_PATH = Path(__file__).resolve().parent.parent / "triage.db"


def get_db_path() -> str:
    """Retorna o caminho do banco SQLite configurado via env ou padrão."""
    return os.environ.get("TRIAGE_DB_PATH", str(DEFAULT_DB_PATH))


@contextmanager
def get_connection() -> Iterator[sqlite3.Connection]:
    """Abre uma conexão SQLite com Row factory e commit/rollback automático."""
    conn = sqlite3.connect(get_db_path(), check_same_thread=False)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def init_db() -> None:
    """Cria as tabelas principais caso ainda não existam."""
    with get_connection() as conn:
        conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS triage_rules (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                keywords TEXT NOT NULL,
                category TEXT NOT NULL,
                queue TEXT NOT NULL,
                weight INTEGER NOT NULL DEFAULT 20,
                active INTEGER NOT NULL DEFAULT 1,
                created_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS tickets (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                requester_name TEXT NOT NULL,
                department TEXT NOT NULL,
                title TEXT NOT NULL,
                description TEXT NOT NULL,
                reported_impact TEXT NOT NULL DEFAULT 'Médio',
                category TEXT NOT NULL,
                priority TEXT NOT NULL,
                queue TEXT NOT NULL,
                status TEXT NOT NULL DEFAULT 'Aberto',
                triage_reason TEXT NOT NULL,
                triage_score INTEGER NOT NULL DEFAULT 0,
                is_manual_override INTEGER NOT NULL DEFAULT 0,
                manual_note TEXT,
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL
            );
            """
        )
