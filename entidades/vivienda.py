"""Entidad Vivienda que extiende Propiedad."""
from __future__ import annotations

from dataclasses import dataclass

from .propiedad import Propiedad


@dataclass
class Vivienda(Propiedad):
    ambientes: int
    banos: int
    cochera: bool
    antiguedad: int
    estadoFisico: str
    tipoOperacion: str  # 'venta' o 'alquiler'

    def __post_init__(self) -> None:
        super().__post_init__()
        if self.ambientes <= 0:
            raise ValueError("ambientes debe ser mayor que 0")
        if self.banos < 0:
            raise ValueError("banos no puede ser negativo")
        if self.antiguedad < 0:
            raise ValueError("antiguedad no puede ser negativa")
        if not self.estadoFisico:
            raise ValueError("estadoFisico es requerido")
        # Tipo de operación
        op = (self.tipoOperacion or "").strip().lower()
        if op not in {"venta", "alquiler"}:
            raise ValueError("tipoOperacion debe ser 'venta' o 'alquiler'")

    def tipo(self) -> str:  # pragma: no cover - simple constante
        return "Vivienda"
