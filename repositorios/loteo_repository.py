"""Repositorio de Loteos."""
from __future__ import annotations

from typing import List, Optional
import sqlite3

from entidades.loteo import Loteo
from repositorios.base_repository import BaseRepository


class LoteoRepository(BaseRepository):
    @staticmethod
    def _row_to_loteo(row: sqlite3.Row) -> Loteo:
        return Loteo(
            id=row["id"],
            nombre=row["nombre"] if "nombre" in row.keys() else "",
            ubicacion=row["ubicacion"],
            estado=row["estado"],
            agua=bool(row["agua"]),
            luz=bool(row["luz"]),
            gas=bool(row["gas"]),
            cloacas=bool(row["cloacas"]),
        )

    def create(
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
        with self.connection() as conn:
            cur = conn.cursor()
            cur.execute(
                (
                    "INSERT INTO loteos (nombre, ubicacion, estado, agua, luz, gas, cloacas) "
                    "VALUES (?, ?, ?, ?, ?, ?, ?)"
                ),
                (
                    nombre,
                    ubicacion,
                    estado,
                    1 if agua else 0,
                    1 if luz else 0,
                    1 if gas else 0,
                    1 if cloacas else 0,
                ),
            )
            lid = cur.lastrowid
            cur.execute("SELECT * FROM loteos WHERE id = ?", (lid,))
            row = cur.fetchone()
            assert row is not None
            return self._row_to_loteo(row)

    def list_all(self) -> List[Loteo]:
        with self.connection() as conn:
            cur = conn.cursor()
            cur.execute("SELECT * FROM loteos ORDER BY id ASC")
            return [self._row_to_loteo(r) for r in cur.fetchall()]

    def find_by_id(self, loteo_id: int) -> Optional[Loteo]:
        with self.connection() as conn:
            cur = conn.cursor()
            cur.execute("SELECT * FROM loteos WHERE id = ?", (loteo_id,))
            row = cur.fetchone()
            return self._row_to_loteo(row) if row else None

    def update(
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
        fields: list[str] = []
        params: list[object] = []
        if nombre is not None:
            fields.append("nombre = ?")
            params.append(nombre)
        if ubicacion is not None:
            fields.append("ubicacion = ?")
            params.append(ubicacion)
        if estado is not None:
            fields.append("estado = ?")
            params.append(estado)
        if agua is not None:
            fields.append("agua = ?")
            params.append(1 if agua else 0)
        if luz is not None:
            fields.append("luz = ?")
            params.append(1 if luz else 0)
        if gas is not None:
            fields.append("gas = ?")
            params.append(1 if gas else 0)
        if cloacas is not None:
            fields.append("cloacas = ?")
            params.append(1 if cloacas else 0)
        if not fields:
            ent = self.find_by_id(loteo_id)
            assert ent is not None
            return ent
        params.append(loteo_id)
        with self.connection() as conn:
            cur = conn.cursor()
            q = "UPDATE loteos SET " + ", ".join(fields) + " WHERE id = ?"
            cur.execute(q, params)
            cur.execute("SELECT * FROM loteos WHERE id = ?", (loteo_id,))
            row = cur.fetchone()
            assert row is not None
            return self._row_to_loteo(row)

    def delete(self, loteo_id: int) -> bool:
        with self.connection() as conn:
            cur = conn.cursor()
            cur.execute("DELETE FROM loteos WHERE id = ?", (loteo_id,))
            return cur.rowcount > 0
