"""Punto de entrada de la aplicación.

Ejecuta la inicialización de DB y luego levanta la app Tkinter.
"""
from config.db_init import init_db
from core.app import main


if __name__ == "__main__":
    init_db()
    main()

