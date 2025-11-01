"""Servicio para terrenos."""
from __future__ import annotations

from typing import List, Optional

from entidades.terreno import Terreno
from repositorios.terreno_repository import TerrenoRepository


def _norm_str(value: Optional[str]) -> Optional[str]:
    if value is None:
        return None
    v = value.strip()
    return v or None


class TerrenoService:
    def __init__(self) -> None:
        self.repo = TerrenoRepository()

    def list_terrenos(self) -> List[Terreno]:
        return self.repo.list_all()

    def get_terreno(self, terreno_id: int) -> Terreno | None:
        return self.repo.find_by_id(terreno_id)

    def create_terreno(
        self,
        *,
        nomenclatura: str,
        direccion: str,
        superficie: float,
        estado: str,
        numeroLote: int,
        manzana: str,
        orientacion: str,
        precioBase: float,
        loteo_id: int | None = None,
    ) -> Terreno:
        nom = _norm_str(nomenclatura)
        dir_ = _norm_str(direccion)
        est = _norm_str(estado)
        manz = _norm_str(manzana)
        ori = _norm_str(orientacion)
        if not all([nom, dir_, est, manz, ori]):
            raise ValueError("Campos de texto obligatorios vacíos")
        existing = self.repo.find_by_nomenclatura(nom)
        if existing:
            return existing
        return self.repo.create(
            nomenclatura=nom,
            direccion=dir_,
            superficie=float(superficie),
            estado=est,
            numeroLote=int(numeroLote),
            manzana=manz,
            orientacion=ori,
            precioBase=float(precioBase),
            loteo_id=int(loteo_id) if loteo_id is not None else None,
        )

    def update_terreno(
        self,
        terreno_id: int,
        *,
        nomenclatura: Optional[str] = None,
        direccion: Optional[str] = None,
        superficie: Optional[float] = None,
        estado: Optional[str] = None,
        numeroLote: Optional[int] = None,
        manzana: Optional[str] = None,
        orientacion: Optional[str] = None,
        precioBase: Optional[float] = None,
        loteo_id: Optional[int] = None,
    ) -> Terreno:
        return self.repo.update(
            terreno_id,
            nomenclatura=_norm_str(nomenclatura) if nomenclatura is not None else None,
            direccion=_norm_str(direccion) if direccion is not None else None,
            superficie=float(superficie) if superficie is not None else None,
            estado=_norm_str(estado) if estado is not None else None,
            numeroLote=int(numeroLote) if numeroLote is not None else None,
            manzana=_norm_str(manzana) if manzana is not None else None,
            orientacion=_norm_str(orientacion) if orientacion is not None else None,
            precioBase=float(precioBase) if precioBase is not None else None,
            loteo_id=int(loteo_id) if loteo_id is not None else None,
        )

    def delete_terreno(self, terreno_id: int) -> bool:
        return self.repo.delete(terreno_id)
