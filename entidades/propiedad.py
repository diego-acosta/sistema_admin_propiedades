"""Clase abstracta Propiedad basada en el diagrama.

Atributos comunes:
 - id: Optional[int]
 - nomenclatura: str
 - direccion: str
 - superficie: float
 - estado: str

Se define como dataclass para mantener consistencia con el resto
de entidades del proyecto y facilitar la construcción inmutable.
"""
from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Optional


@dataclass
class Propiedad(ABC):
    id: Optional[int]
    nomenclatura: str
    direccion: str
    superficie: float
    estado: str

    def __post_init__(self) -> None:
        if self.superficie <= 0:
            raise ValueError("superficie debe ser mayor que 0")
        if not self.nomenclatura:
            raise ValueError("nomenclatura es requerida")
        if not self.direccion:
            raise ValueError("direccion es requerida")
        if not self.estado:
            raise ValueError("estado es requerido")

    @property
    def disponible(self) -> bool:
        """Indica si la propiedad se considera disponible.

        La lógica es básica y puede ajustarse más adelante según
        las transiciones de estado que se definan (reservada, vendida, etc.).
        """
        return self.estado.strip().lower() in {"disponible", "publicada", "libre"}

    @abstractmethod
    def tipo(self) -> str:
        """Nombre del tipo concreto de propiedad.

        Ejemplos: "Vivienda", "LocalComercial", "Terreno".
        """
        raise NotImplementedError

