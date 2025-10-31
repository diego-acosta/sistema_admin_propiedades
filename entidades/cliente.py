"""Entidad Cliente."""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from typing import Optional


@dataclass
class Cliente:
    id: Optional[int]
    nombre: str
    dni: Optional[str]
    cuit: Optional[str]
    telefono: Optional[str]
    mail: Optional[str]
    direccion: Optional[str]
    is_active: bool
    created_at: str

    @staticmethod
    def now_iso() -> str:
        return datetime.utcnow().isoformat()

