"""Repositorio de usuarios."""
from __future__ import annotations

from typing import List, Optional
import sqlite3

from entidades.user import User
from repositorios.base_repository import BaseRepository


class UserRepository(BaseRepository):
    """Operaciones CRUD básicas y consultas específicas para usuarios."""

    @staticmethod
    def _row_to_user(row: sqlite3.Row) -> User:
        return User(
            id=row["id"],
            username=row["username"],
            full_name=row["full_name"] if "full_name" in row.keys() else None,
            email=row["email"] if "email" in row.keys() else None,
            role=row["role"] if "role" in row.keys() else "user",
            password_hash=row["password_hash"],
            is_active=bool(row["is_active"]),
            created_at=row["created_at"],
        )

    def find_by_username(self, username: str) -> Optional[User]:
        with self.connection() as conn:
            cur = conn.cursor()
            cur.execute("SELECT * FROM users WHERE username = ?", (username,))
            row = cur.fetchone()
            if row is None:
                return None
            return self._row_to_user(row)

    def find_by_id(self, user_id: int) -> Optional[User]:
        with self.connection() as conn:
            cur = conn.cursor()
            cur.execute("SELECT * FROM users WHERE id = ?", (user_id,))
            row = cur.fetchone()
            if row is None:
                return None
            return self._row_to_user(row)

    def create(
        self,
        username: str,
        password_hash: str,
        full_name: Optional[str] = None,
        email: Optional[str] = None,
        role: str = "user",
        is_active: bool = True,
    ) -> User:
        with self.connection() as conn:
            cur = conn.cursor()
            cur.execute(
                (
                    "INSERT INTO users (username, password_hash, is_active, created_at, full_name, email, role) "
                    "VALUES (?, ?, ?, datetime('now'), ?, ?, ?)"
                ),
                (username, password_hash, 1 if is_active else 0, full_name, email, role),
            )
            user_id = cur.lastrowid
            cur.execute("SELECT * FROM users WHERE id = ?", (user_id,))
            row = cur.fetchone()
            assert row is not None
            return self._row_to_user(row)

    def list_all(self) -> List[User]:
        with self.connection() as conn:
            cur = conn.cursor()
            cur.execute("SELECT * FROM users ORDER BY id ASC")
            rows = cur.fetchall()
            return [self._row_to_user(r) for r in rows]

    def exists_admin(self) -> bool:
        with self.connection() as conn:
            cur = conn.cursor()
            cur.execute("SELECT 1 FROM users WHERE username = 'admin' LIMIT 1")
            return cur.fetchone() is not None

    def update(
        self,
        user_id: int,
        *,
        username: Optional[str] = None,
        full_name: Optional[str] = None,
        email: Optional[str] = None,
        role: Optional[str] = None,
        is_active: Optional[bool] = None,
        password_hash: Optional[str] = None,
    ) -> User:
        """Actualiza campos del usuario y retorna la entidad actualizada."""
        fields = []
        params: list[object] = []
        if username is not None:
            fields.append("username = ?")
            params.append(username)
        if full_name is not None:
            fields.append("full_name = ?")
            params.append(full_name)
        if email is not None:
            fields.append("email = ?")
            params.append(email)
        if role is not None:
            fields.append("role = ?")
            params.append(role)
        if is_active is not None:
            fields.append("is_active = ?")
            params.append(1 if is_active else 0)
        if password_hash is not None:
            fields.append("password_hash = ?")
            params.append(password_hash)

        if not fields:
            # Nada para actualizar; retornar el actual
            user = self.find_by_id(user_id)
            assert user is not None
            return user

        params.append(user_id)
        with self.connection() as conn:
            cur = conn.cursor()
            cur.execute(f"UPDATE users SET {', '.join(fields)} WHERE id = ?", params)
            cur.execute("SELECT * FROM users WHERE id = ?", (user_id,))
            row = cur.fetchone()
            assert row is not None
            return self._row_to_user(row)

    def delete(self, user_id: int) -> bool:
        """Elimina un usuario por id. Retorna True si afectó filas."""
        with self.connection() as conn:
            cur = conn.cursor()
            cur.execute("DELETE FROM users WHERE id = ?", (user_id,))
            return cur.rowcount > 0
