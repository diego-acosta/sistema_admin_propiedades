"""Entidad User."""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from typing import Optional


@dataclass
class User:
    id: Optional[int]
    username: str
    full_name: Optional[str]
    email: Optional[str]
    role: str
    password_hash: str
    is_active: bool
    created_at: str

    @staticmethod
    def now_iso() -> str:
        return datetime.utcnow().isoformat()
