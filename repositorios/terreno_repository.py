"""Repositorio de terrenos."""
from __future__ import annotations

from typing import List, Optional
import sqlite3

from entidades.terreno import Terreno
from repositorios.base_repository import BaseRepository


class TerrenoRepository(BaseRepository):
    @staticmethod
    def _row_to_terreno(row: sqlite3.Row) -> Terreno:
        return Terreno(
            id=row["id"],
            nomenclatura=row["nomenclatura"],
            direccion=row["direccion"],
            superficie=float(row["superficie"]),
            estado=row["estado"],
            numeroLote=int(row["numeroLote"]),
            manzana=row["manzana"],
            orientacion=row["orientacion"],
            precioBase=float(row["precioBase"]),
            loteo_id=row["loteo_id"] if "loteo_id" in row.keys() else None,
        )

    def create(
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
        with self.connection() as conn:
            cur = conn.cursor()
            cur.execute(
                (
                    "INSERT INTO terrenos (nomenclatura, direccion, superficie, estado, numeroLote, manzana, orientacion, precioBase, loteo_id) "
                    "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)"
                ),
                (
                    nomenclatura,
                    direccion,
                    superficie,
                    estado,
                    numeroLote,
                    manzana,
                    orientacion,
                    precioBase,
                    loteo_id,
                ),
            )
            tid = cur.lastrowid
            cur.execute("SELECT * FROM terrenos WHERE id = ?", (tid,))
            row = cur.fetchone()
            assert row is not None
            return self._row_to_terreno(row)

    def list_all(self) -> List[Terreno]:
        with self.connection() as conn:
            cur = conn.cursor()
            cur.execute("SELECT * FROM terrenos ORDER BY id ASC")
            rows = cur.fetchall()
            return [self._row_to_terreno(r) for r in rows]

    def find_by_id(self, terreno_id: int) -> Optional[Terreno]:
        with self.connection() as conn:
            cur = conn.cursor()
            cur.execute("SELECT * FROM terrenos WHERE id = ?", (terreno_id,))
            row = cur.fetchone()
            return self._row_to_terreno(row) if row else None

    def find_by_nomenclatura(self, nomenclatura: str) -> Optional[Terreno]:
        with self.connection() as conn:
            cur = conn.cursor()
            cur.execute("SELECT * FROM terrenos WHERE nomenclatura = ?", (nomenclatura,))
            row = cur.fetchone()
            return self._row_to_terreno(row) if row else None

    def update(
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
        if numeroLote is not None:
            fields.append("numeroLote = ?")
            params.append(numeroLote)
        if manzana is not None:
            fields.append("manzana = ?")
            params.append(manzana)
        if orientacion is not None:
            fields.append("orientacion = ?")
            params.append(orientacion)
        if precioBase is not None:
            fields.append("precioBase = ?")
            params.append(precioBase)
        if loteo_id is not None:
            fields.append("loteo_id = ?")
            params.append(loteo_id)

        if not fields:
            ent = self.find_by_id(terreno_id)
            assert ent is not None
            return ent

        params.append(terreno_id)
        with self.connection() as conn:
            cur = conn.cursor()
            query = "UPDATE terrenos SET " + ", ".join(fields) + " WHERE id = ?"
            cur.execute(query, params)
            cur.execute("SELECT * FROM terrenos WHERE id = ?", (terreno_id,))
            row = cur.fetchone()
            assert row is not None
            return self._row_to_terreno(row)

    def delete(self, terreno_id: int) -> bool:
        with self.connection() as conn:
            cur = conn.cursor()
            cur.execute("DELETE FROM terrenos WHERE id = ?", (terreno_id,))
            return cur.rowcount > 0
