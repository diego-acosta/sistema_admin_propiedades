"""Entidad Loteo."""
from __future__ import annotations

from dataclasses import dataclass
from typing import Optional


@dataclass
class Loteo:
    id: Optional[int]
    nombre: str
    ubicacion: str
    estado: str
    agua: bool
    luz: bool
    gas: bool
    cloacas: bool

    def __post_init__(self) -> None:
        if not self.nombre:
            raise ValueError("nombre es requerido")
        if not self.ubicacion:
            raise ValueError("ubicacion es requerida")
        if not self.estado:
            raise ValueError("estado es requerido")
