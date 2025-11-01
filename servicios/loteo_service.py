"""Servicio para Loteos."""
from __future__ import annotations

from typing import List, Optional

from entidades.loteo import Loteo
from repositorios.loteo_repository import LoteoRepository


def _norm(value: Optional[str]) -> Optional[str]:
    if value is None:
        return None
    v = value.strip()
    return v or None


class LoteoService:
    def __init__(self) -> None:
        self.repo = LoteoRepository()

    def list_loteos(self) -> List[Loteo]:
        return self.repo.list_all()

    def get_loteo(self, loteo_id: int) -> Loteo | None:
        return self.repo.find_by_id(loteo_id)

    def create_loteo(
        self,
        *,
        nombre: str,
        ubicacion: str,
        estado: str,
        agua: bool,
        luz: bool,
        gas: bool,
        cloacas: bool,
    ) -> Loteo:
        nom = _norm(nombre)
        ub = _norm(ubicacion)
        es = _norm(estado)
        if not nom or not ub or not es:
            raise ValueError("Nombre, ubicación y estado son obligatorios")
        return self.repo.create(
            nombre=nom,
            ubicacion=ub,
            estado=es,
            agua=bool(agua),
            luz=bool(luz),
            gas=bool(gas),
            cloacas=bool(cloacas),
        )

    def update_loteo(
        self,
        loteo_id: int,
        *,
        nombre: Optional[str] = None,
        ubicacion: Optional[str] = None,
        estado: Optional[str] = None,
        agua: Optional[bool] = None,
        luz: Optional[bool] = None,
        gas: Optional[bool] = None,
        cloacas: Optional[bool] = None,
    ) -> Loteo:
        return self.repo.update(
            loteo_id,
            nombre=_norm(nombre) if nombre is not None else None,
            ubicacion=_norm(ubicacion) if ubicacion is not None else None,
            estado=_norm(estado) if estado is not None else None,
            agua=agua,
            luz=luz,
            gas=gas,
            cloacas=cloacas,
        )

    def delete_loteo(self, loteo_id: int) -> bool:
        return self.repo.delete(loteo_id)
