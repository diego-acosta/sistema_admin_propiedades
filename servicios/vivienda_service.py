"""Servicio para viviendas con validaciones y normalización."""
from __future__ import annotations

from typing import List, Optional

from entidades.vivienda import Vivienda
from repositorios.vivienda_repository import ViviendaRepository


def _norm_str(value: Optional[str]) -> Optional[str]:
    if value is None:
        return None
    v = value.strip()
    return v or None


class ViviendaService:
    def __init__(self) -> None:
        self.repo = ViviendaRepository()

    def list_viviendas(self) -> List[Vivienda]:
        return self.repo.list_all()

    def get_vivienda(self, vivienda_id: int) -> Vivienda | None:
        return self.repo.find_by_id(vivienda_id)

    def create_vivienda(
        self,
        *,
        nomenclatura: str,
        direccion: str,
        superficie: float,
        estado: str,
        ambientes: int,
        banos: int,
        cochera: bool,
        antiguedad: int,
        estadoFisico: str,
        tipoOperacion: str,
    ) -> Vivienda:
        nom = _norm_str(nomenclatura)
        dir_ = _norm_str(direccion)
        est = _norm_str(estado)
        est_f = _norm_str(estadoFisico)
        if not nom or not dir_ or not est or not est_f:
            raise ValueError("Campos de texto obligatorios vacíos")
        op = _norm_str(tipoOperacion)
        if op not in {"venta", "alquiler"}:
            raise ValueError("tipoOperacion inválido")
        existing = self.repo.find_by_nomenclatura(nom)
        if existing:
            return existing
        return self.repo.create(
            nomenclatura=nom,
            direccion=dir_,
            superficie=float(superficie),
            estado=est,
            ambientes=int(ambientes),
            banos=int(banos),
            cochera=bool(cochera),
            antiguedad=int(antiguedad),
            estadoFisico=est_f,
            tipoOperacion=op,  # type: ignore[arg-type]
        )

    def update_vivienda(
        self,
        vivienda_id: int,
        *,
        nomenclatura: Optional[str] = None,
        direccion: Optional[str] = None,
        superficie: Optional[float] = None,
        estado: Optional[str] = None,
        ambientes: Optional[int] = None,
        banos: Optional[int] = None,
        cochera: Optional[bool] = None,
        antiguedad: Optional[int] = None,
        estadoFisico: Optional[str] = None,
        tipoOperacion: Optional[str] = None,
    ) -> Vivienda:
        return self.repo.update(
            vivienda_id,
            nomenclatura=_norm_str(nomenclatura) if nomenclatura is not None else None,
            direccion=_norm_str(direccion) if direccion is not None else None,
            superficie=float(superficie) if superficie is not None else None,
            estado=_norm_str(estado) if estado is not None else None,
            ambientes=int(ambientes) if ambientes is not None else None,
            banos=int(banos) if banos is not None else None,
            cochera=bool(cochera) if cochera is not None else None,
            antiguedad=int(antiguedad) if antiguedad is not None else None,
            estadoFisico=_norm_str(estadoFisico) if estadoFisico is not None else None,
            tipoOperacion=(_norm_str(tipoOperacion) if tipoOperacion is not None else None),
        )

    def delete_vivienda(self, vivienda_id: int) -> bool:
        return self.repo.delete(vivienda_id)
