"""Entidad LocalComercial que extiende Propiedad."""
from __future__ import annotations

from dataclasses import dataclass

from .propiedad import Propiedad


@dataclass
class LocalComercial(Propiedad):
    superficieCubierta: float
    rubro: str
    tipoOperacion: str  # 'venta' o 'alquiler'

    def __post_init__(self) -> None:
        super().__post_init__()
        if self.superficieCubierta <= 0:
            raise ValueError("superficieCubierta debe ser mayor que 0")
        if self.superficieCubierta > self.superficie:
            raise ValueError("superficieCubierta no puede exceder superficie total")
        if not self.rubro:
            raise ValueError("rubro es requerido")
        op = (self.tipoOperacion or "").strip().lower()
        if op not in {"venta", "alquiler"}:
            raise ValueError("tipoOperacion debe ser 'venta' o 'alquiler'")

    def tipo(self) -> str:  # pragma: no cover - simple constante
        return "LocalComercial"
