"""Base para repositorios SQLite con helpers de conexión."""
from __future__ import annotations

import sqlite3
from contextlib import contextmanager
from typing import Iterator

from config.settings import DB_PATH


class BaseRepository:
    """Provee helpers para abrir conexiones y transacciones."""

    def _open_connection(self) -> sqlite3.Connection:
        conn = sqlite3.connect(DB_PATH)
        conn.row_factory = sqlite3.Row
        return conn

    @contextmanager
    def connection(self) -> Iterator[sqlite3.Connection]:
        """Context manager para uso transaccional con commit/rollback."""
        conn = self._open_connection()
        try:
            yield conn
            conn.commit()
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()

