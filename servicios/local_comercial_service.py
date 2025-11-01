"""Servicio para locales comerciales."""
from __future__ import annotations

from typing import List, Optional

from entidades.local_comercial import LocalComercial
from repositorios.local_comercial_repository import LocalComercialRepository


def _norm_str(value: Optional[str]) -> Optional[str]:
    if value is None:
        return None
    v = value.strip()
    return v or None


class LocalComercialService:
    def __init__(self) -> None:
        self.repo = LocalComercialRepository()

    def list_locales(self) -> List[LocalComercial]:
        return self.repo.list_all()

    def get_local(self, local_id: int) -> LocalComercial | None:
        return self.repo.find_by_id(local_id)

    def create_local(
        self,
        *,
        nomenclatura: str,
        direccion: str,
        superficie: float,
        estado: str,
        superficieCubierta: float,
        rubro: str,
        tipoOperacion: str,
    ) -> LocalComercial:
        nom = _norm_str(nomenclatura)
        dir_ = _norm_str(direccion)
        est = _norm_str(estado)
        rub = _norm_str(rubro)
        if not all([nom, dir_, est, rub]):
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
            superficieCubierta=float(superficieCubierta),
            rubro=rub,
            tipoOperacion=op,  # type: ignore[arg-type]
        )

    def update_local(
        self,
        local_id: int,
        *,
        nomenclatura: Optional[str] = None,
        direccion: Optional[str] = None,
        superficie: Optional[float] = None,
        estado: Optional[str] = None,
        superficieCubierta: Optional[float] = None,
        rubro: Optional[str] = None,
        tipoOperacion: Optional[str] = None,
    ) -> LocalComercial:
        return self.repo.update(
            local_id,
            nomenclatura=_norm_str(nomenclatura) if nomenclatura is not None else None,
            direccion=_norm_str(direccion) if direccion is not None else None,
            superficie=float(superficie) if superficie is not None else None,
            estado=_norm_str(estado) if estado is not None else None,
            superficieCubierta=float(superficieCubierta) if superficieCubierta is not None else None,
            rubro=_norm_str(rubro) if rubro is not None else None,
            tipoOperacion=_norm_str(tipoOperacion) if tipoOperacion is not None else None,
        )

    def delete_local(self, local_id: int) -> bool:
        return self.repo.delete(local_id)
