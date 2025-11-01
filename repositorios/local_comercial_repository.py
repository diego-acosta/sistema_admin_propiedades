"""Repositorio de locales comerciales."""
from __future__ import annotations

from typing import List, Optional
import sqlite3

from entidades.local_comercial import LocalComercial
from repositorios.base_repository import BaseRepository


class LocalComercialRepository(BaseRepository):
    @staticmethod
    def _row_to_local(row: sqlite3.Row) -> LocalComercial:
        return LocalComercial(
            id=row["id"],
            nomenclatura=row["nomenclatura"],
            direccion=row["direccion"],
            superficie=float(row["superficie"]),
            estado=row["estado"],
            superficieCubierta=float(row["superficieCubierta"]),
            rubro=row["rubro"],
            tipoOperacion=row["tipoOperacion"] if "tipoOperacion" in row.keys() else "venta",
        )

    def create(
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
        with self.connection() as conn:
            cur = conn.cursor()
            cur.execute(
                (
                    "INSERT INTO locales_comerciales (nomenclatura, direccion, superficie, estado, superficieCubierta, rubro, tipoOperacion) "
                    "VALUES (?, ?, ?, ?, ?, ?, ?)"
                ),
                (
                    nomenclatura,
                    direccion,
                    superficie,
                    estado,
                    superficieCubierta,
                    rubro,
                    tipoOperacion,
                ),
            )
            lid = cur.lastrowid
            cur.execute("SELECT * FROM locales_comerciales WHERE id = ?", (lid,))
            row = cur.fetchone()
            assert row is not None
            return self._row_to_local(row)

    def list_all(self) -> List[LocalComercial]:
        with self.connection() as conn:
            cur = conn.cursor()
            cur.execute("SELECT * FROM locales_comerciales ORDER BY id ASC")
            rows = cur.fetchall()
            return [self._row_to_local(r) for r in rows]

    def find_by_id(self, local_id: int) -> Optional[LocalComercial]:
        with self.connection() as conn:
            cur = conn.cursor()
            cur.execute("SELECT * FROM locales_comerciales WHERE id = ?", (local_id,))
            row = cur.fetchone()
            return self._row_to_local(row) if row else None

    def find_by_nomenclatura(self, nomenclatura: str) -> Optional[LocalComercial]:
        with self.connection() as conn:
            cur = conn.cursor()
            cur.execute(
                "SELECT * FROM locales_comerciales WHERE nomenclatura = ?",
                (nomenclatura,),
            )
            row = cur.fetchone()
            return self._row_to_local(row) if row else None

    def update(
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
        fields: list[str] = []
        params: list[object] = []
        if nomenclatura is not None:
            fields.append("nomenclatura = ?")
            params.append(nomenclatura)
        if direccion is not None:
            fields.append("direccion = ?")
            params.append(direccion)
        if superficie is not None:
            fields.append("superficie = ?")
            params.append(superficie)
        if estado is not None:
            fields.append("estado = ?")
            params.append(estado)
        if superficieCubierta is not None:
            fields.append("superficieCubierta = ?")
            params.append(superficieCubierta)
        if rubro is not None:
            fields.append("rubro = ?")
            params.append(rubro)
        if tipoOperacion is not None:
            fields.append("tipoOperacion = ?")
            params.append(tipoOperacion)

        if not fields:
            ent = self.find_by_id(local_id)
            assert ent is not None
            return ent

        params.append(local_id)
        with self.connection() as conn:
            cur = conn.cursor()
            query = (
                "UPDATE locales_comerciales SET " + ", ".join(fields) + " WHERE id = ?"
            )
            cur.execute(query, params)
            cur.execute("SELECT * FROM locales_comerciales WHERE id = ?", (local_id,))
            row = cur.fetchone()
            assert row is not None
            return self._row_to_local(row)

    def delete(self, local_id: int) -> bool:
        with self.connection() as conn:
            cur = conn.cursor()
            cur.execute("DELETE FROM locales_comerciales WHERE id = ?", (local_id,))
            return cur.rowcount > 0
