"""Servicio de clientes con validaciones mínimas."""
from __future__ import annotations

from typing import List, Optional

from entidades.cliente import Cliente
from repositorios.cliente_repository import ClienteRepository


def _normalize_doc(value: Optional[str]) -> Optional[str]:
    if not value:
        return None
    # Quitar espacios, guiones y puntos
    return "".join(ch for ch in value if ch.isdigit()) or None


class ClienteService:
    def __init__(self) -> None:
        self.repo = ClienteRepository()

    def list_clientes(self) -> List[Cliente]:
        return self.repo.list_all()

    def create_cliente(
        self,
        nombre: str,
        dni: Optional[str] = None,
        cuit: Optional[str] = None,
        telefono: Optional[str] = None,
        mail: Optional[str] = None,
        direccion: Optional[str] = None,
    ) -> Cliente:
        if not nombre or not nombre.strip():
            raise ValueError("El nombre es obligatorio")

        dni_n = _normalize_doc(dni)
        cuit_n = _normalize_doc(cuit)

        # Verificar duplicados si se proporcionan
        if dni_n:
            existing = self.repo.find_by_dni(dni_n)
            if existing:
                return existing
        if cuit_n:
            existing = self.repo.find_by_cuit(cuit_n)
            if existing:
                return existing

        return self.repo.create(
            nombre=nombre.strip(),
            dni=dni_n,
            cuit=cuit_n,
            telefono=telefono.strip() if telefono else None,
            mail=mail.strip() if mail else None,
            direccion=direccion.strip() if direccion else None,
        )

