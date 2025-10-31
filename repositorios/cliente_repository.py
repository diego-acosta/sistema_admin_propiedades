"""Repositorio de clientes."""
from __future__ import annotations

from typing import List, Optional
import sqlite3

from entidades.cliente import Cliente
from repositorios.base_repository import BaseRepository


class ClienteRepository(BaseRepository):
    """CRUD de clientes y búsquedas por DNI/CUIT."""

    @staticmethod
    def _row_to_cliente(row: sqlite3.Row) -> Cliente:
        return Cliente(
            id=row["id"],
            nombre=row["nombre"],
            dni=row["dni"],
            cuit=row["cuit"],
            telefono=row["telefono"],
            mail=row["mail"],
            direccion=row["direccion"],
            is_active=bool(row["is_active"]),
            created_at=row["created_at"],
        )

    def create(
        self,
        nombre: str,
        dni: Optional[str] = None,
        cuit: Optional[str] = None,
        telefono: Optional[str] = None,
        mail: Optional[str] = None,
        direccion: Optional[str] = None,
        is_active: bool = True,
    ) -> Cliente:
        # Unicidad suave: si existe DNI o CUIT, no duplicar
        existing_dni = self.find_by_dni(dni) if dni else None
        if existing_dni is not None:
            return existing_dni
        existing_cuit = self.find_by_cuit(cuit) if cuit else None
        if existing_cuit is not None:
            return existing_cuit

        with self.connection() as conn:
            cur = conn.cursor()
            cur.execute(
                (
                    "INSERT INTO clientes (nombre, dni, cuit, telefono, mail, direccion, is_active, created_at) "
                    "VALUES (?, ?, ?, ?, ?, ?, ?, datetime('now'))"
                ),
                (
                    nombre,
                    dni,
                    cuit,
                    telefono,
                    mail,
                    direccion,
                    1 if is_active else 0,
                ),
            )
            cid = cur.lastrowid
            cur.execute("SELECT * FROM clientes WHERE id = ?", (cid,))
            row = cur.fetchone()
            assert row is not None
            return self._row_to_cliente(row)

    def list_all(self) -> List[Cliente]:
        with self.connection() as conn:
            cur = conn.cursor()
            cur.execute("SELECT * FROM clientes ORDER BY id ASC")
            rows = cur.fetchall()
            return [self._row_to_cliente(r) for r in rows]

    def find_by_dni(self, dni: Optional[str]) -> Optional[Cliente]:
        if not dni:
            return None
        with self.connection() as conn:
            cur = conn.cursor()
            cur.execute("SELECT * FROM clientes WHERE dni = ? LIMIT 1", (dni,))
            row = cur.fetchone()
            return self._row_to_cliente(row) if row else None

    def find_by_cuit(self, cuit: Optional[str]) -> Optional[Cliente]:
        if not cuit:
            return None
        with self.connection() as conn:
            cur = conn.cursor()
            cur.execute("SELECT * FROM clientes WHERE cuit = ? LIMIT 1", (cuit,))
            row = cur.fetchone()
            return self._row_to_cliente(row) if row else None

