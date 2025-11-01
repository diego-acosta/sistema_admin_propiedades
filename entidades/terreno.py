"""Entidad Terreno que extiende Propiedad."""
from __future__ import annotations

from dataclasses import dataclass

from .propiedad import Propiedad


@dataclass
class Terreno(Propiedad):
    numeroLote: int
    manzana: str
    orientacion: str
    precioBase: float
    loteo_id: int | None = None

    def __post_init__(self) -> None:
        super().__post_init__()
        if self.numeroLote <= 0:
            raise ValueError("numeroLote debe ser mayor que 0")
        if not self.manzana:
            raise ValueError("manzana es requerida")
        if not self.orientacion:
            raise ValueError("orientacion es requerida")
        if self.precioBase < 0:
            raise ValueError("precioBase no puede ser negativo")
        if self.loteo_id is not None and self.loteo_id <= 0:
            raise ValueError("loteo_id debe ser positivo si se especifica")

    def tipo(self) -> str:  # pragma: no cover - simple constante
        return "Terreno"
