"""Servicio de autenticación y helpers de contraseña."""
from __future__ import annotations

from typing import Optional
import bcrypt

from entidades.user import User
from repositorios.user_repository import UserRepository


def hash_password(plain: str) -> str:
    """Genera hash bcrypt para la contraseña dada."""
    salt = bcrypt.gensalt()
    hashed = bcrypt.hashpw(plain.encode("utf-8"), salt)
    return hashed.decode("utf-8")


def verify_password(plain: str, hashed: str) -> bool:
    """Verifica si `plain` coincide con el hash bcrypt `hashed`."""
    try:
        return bcrypt.checkpw(plain.encode("utf-8"), hashed.encode("utf-8"))
    except ValueError:
        return False


def login(username: str, password: str) -> Optional[User]:
    """Busca el usuario por username y verifica la contraseña."""
    repo = UserRepository()
    user = repo.find_by_username(username)
    if user is None or not user.is_active:
        return None
    if verify_password(password, user.password_hash):
        return user
    return None


def get_current_user(username: str) -> Optional[User]:
    """Obtiene usuario actual por nombre (helper simple)."""
    repo = UserRepository()
    return repo.find_by_username(username)

