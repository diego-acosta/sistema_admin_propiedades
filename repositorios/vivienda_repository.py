"""Repositorio de viviendas."""
from __future__ import annotations

from typing import List, Optional
import sqlite3

from entidades.vivienda import Vivienda
from repositorios.base_repository import BaseRepository


class ViviendaRepository(BaseRepository):
    @staticmethod
    def _row_to_vivienda(row: sqlite3.Row) -> Vivienda:
        return Vivienda(
            id=row["id"],
            nomenclatura=row["nomenclatura"],
            direccion=row["direccion"],
            superficie=float(row["superficie"]),
            estado=row["estado"],
            ambientes=int(row["ambientes"]),
            banos=int(row["banos"]),
            cochera=bool(row["cochera"]),
            antiguedad=int(row["antiguedad"]),
            estadoFisico=row["estadoFisico"],
            tipoOperacion=row["tipoOperacion"] if "tipoOperacion" in row.keys() else "venta",
        )

    def create(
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
        with self.connection() as conn:
            cur = conn.cursor()
            cur.execute(
                (
                    "INSERT INTO viviendas (nomenclatura, direccion, superficie, estado, ambientes, banos, cochera, antiguedad, estadoFisico, tipoOperacion) "
                    "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)"
                ),
                (
                    nomenclatura,
                    direccion,
                    superficie,
                    estado,
                    ambientes,
                    banos,
                    1 if cochera else 0,
                    antiguedad,
                    estadoFisico,
                    tipoOperacion,
                ),
            )
            vid = cur.lastrowid
            cur.execute("SELECT * FROM viviendas WHERE id = ?", (vid,))
            row = cur.fetchone()
            assert row is not None
            return self._row_to_vivienda(row)

    def list_all(self) -> List[Vivienda]:
        with self.connection() as conn:
            cur = conn.cursor()
            cur.execute("SELECT * FROM viviendas ORDER BY id ASC")
            rows = cur.fetchall()
            return [self._row_to_vivienda(r) for r in rows]

    def find_by_id(self, vivienda_id: int) -> Optional[Vivienda]:
        with self.connection() as conn:
            cur = conn.cursor()
            cur.execute("SELECT * FROM viviendas WHERE id = ?", (vivienda_id,))
            row = cur.fetchone()
            return self._row_to_vivienda(row) if row else None

    def find_by_nomenclatura(self, nomenclatura: str) -> Optional[Vivienda]:
        with self.connection() as conn:
            cur = conn.cursor()
            cur.execute(
                "SELECT * FROM viviendas WHERE nomenclatura = ?",
                (nomenclatura,),
            )
            row = cur.fetchone()
            return self._row_to_vivienda(row) if row else None

    def update(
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
        if ambientes is not None:
            fields.append("ambientes = ?")
            params.append(ambientes)
        if banos is not None:
            fields.append("banos = ?")
            params.append(banos)
        if cochera is not None:
            fields.append("cochera = ?")
            params.append(1 if cochera else 0)
        if antiguedad is not None:
            fields.append("antiguedad = ?")
            params.append(antiguedad)
        if estadoFisico is not None:
            fields.append("estadoFisico = ?")
            params.append(estadoFisico)
        if tipoOperacion is not None:
            fields.append("tipoOperacion = ?")
            params.append(tipoOperacion)

        if not fields:
            viv = self.find_by_id(vivienda_id)
            assert viv is not None
            return viv

        params.append(vivienda_id)
        with self.connection() as conn:
            cur = conn.cursor()
            query = "UPDATE viviendas SET " + ", ".join(fields) + " WHERE id = ?"
            cur.execute(query, params)
            cur.execute("SELECT * FROM viviendas WHERE id = ?", (vivienda_id,))
            row = cur.fetchone()
            assert row is not None
            return self._row_to_vivienda(row)

    def delete(self, vivienda_id: int) -> bool:
        with self.connection() as conn:
            cur = conn.cursor()
            cur.execute("DELETE FROM viviendas WHERE id = ?", (vivienda_id,))
            return cur.rowcount > 0
