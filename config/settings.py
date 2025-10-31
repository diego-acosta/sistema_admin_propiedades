"""Configuración de la aplicación.

Define rutas, nombre de la base de datos y flags de depuración.
"""
from __future__ import annotations

import os

# Constantes
DB_DIR: str = "data"
DB_PATH: str = os.path.join(DB_DIR, "app.db")
APP_TITLE: str = "Inmobiliaria Desktop"
DEBUG: bool = True

# Crear carpeta data/ si no existe
os.makedirs(DB_DIR, exist_ok=True)

