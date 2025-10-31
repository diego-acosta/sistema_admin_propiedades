"""Servicio para operaciones de usuarios con validaciones básicas."""
from __future__ import annotations

from typing import List, Optional
import re

from entidades.user import User
from repositorios.user_repository import UserRepository


class UserService:
    """Alta y listado básico de usuarios."""

    def __init__(self) -> None:
        self.repo = UserRepository()

    @staticmethod
    def _validate_role(role: Optional[str]) -> str:
        if role is None:
            return "user"
        role_n = role.strip().lower()
        if role_n not in {"user", "admin"}:
            raise ValueError("Rol inválido. Debe ser 'user' o 'admin'.")
        return role_n

    @staticmethod
    def _normalize_email(email: Optional[str]) -> Optional[str]:
        if email is None:
            return None
        email_n = email.strip().lower()
        return email_n or None

    @staticmethod
    def _validate_email(email: Optional[str]) -> Optional[str]:
        email_n = UserService._normalize_email(email)
        if not email_n:
            return None
        # Validación simple de email (no exhaustiva)
        if not re.match(r"^[^@\s]+@[^@\s]+\.[^@\s]+$", email_n):
            raise ValueError("Email inválido.")
        return email_n

    def list_users(self) -> List[User]:
        return self.repo.list_all()

    def create_user(
        self,
        username: str,
        password_hash: str,
        full_name: str | None = None,
        email: str | None = None,
        role: str = "user",
    ) -> User:
        if not username or not username.strip():
            raise ValueError("El username es obligatorio.")
        role_v = self._validate_role(role)
        email_v = self._validate_email(email)
        return self.repo.create(
            username=username,
            password_hash=password_hash,
            full_name=full_name,
            email=email_v,
            role=role_v,
        )

    def update_user(
        self,
        user_id: int,
        *,
        username: str | None = None,
        full_name: str | None = None,
        email: str | None = None,
        role: str | None = None,
        is_active: bool | None = None,
        password_hash: str | None = None,
    ) -> User:
        role_v = self._validate_role(role) if role is not None else None
        email_v = self._validate_email(email) if email is not None else None
        if username is not None and not username.strip():
            raise ValueError("El username no puede estar vacío.")
        return self.repo.update(
            user_id,
            username=username,
            full_name=full_name,
            email=email_v,
            role=role_v,
            is_active=is_active,
            password_hash=password_hash,
        )

    def get_user(self, user_id: int) -> User | None:
        return self.repo.find_by_id(user_id)

    def delete_user(self, user_id: int) -> bool:
        """Elimina un usuario por id. Devuelve True si se eliminó."""
        return self.repo.delete(user_id)
