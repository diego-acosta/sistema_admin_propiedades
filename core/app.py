"""Arranque de la aplicación Tkinter y orquestación del FrameManager."""
from __future__ import annotations

import tkinter as tk
from tkinter import ttk

from config.settings import APP_TITLE
from core.frame_manager import FrameManager

# Importación de Frames
from view.login_frame import LoginFrame
from view.dashboard_frame import DashboardFrame
from view.users_frame import UsersFrame
from view.clients_frame import ClientsFrame
from view.properties_frame import PropertiesFrame
from view.loteos_frame import LoteosFrame


def _apply_theme(root: tk.Tk) -> None:
    """Aplica un tema y estilos básicos para mejorar apariencia."""
    style = ttk.Style(root)
    try:
        if "vista" in style.theme_names():
            style.theme_use("vista")
        elif "clam" in style.theme_names():
            style.theme_use("clam")
    except Exception:
        pass

    # Estilos generales
    style.configure("TButton", padding=(10, 6))
    style.map(
        "TButton",
        relief=[("pressed", "sunken"), ("!pressed", "raised")],
    )
    style.configure("TLabelframe", padding=10)
    style.configure("Treeview", rowheight=26)
    style.configure("Treeview.Heading", font=("Segoe UI", 10, "bold"))
    style.configure("Title.TLabel", font=("Segoe UI", 16, "bold"))


def main() -> None:
    """Crea la raíz Tk, registra frames y lanza mainloop."""
    root = tk.Tk()
    root.title(APP_TITLE)
    # Tamaño inicial estilo splash para Login; luego Dashboard ajusta a grande
    root.geometry("420x300")
    root.minsize(360, 260)

    _apply_theme(root)

    fm = FrameManager(root)
    fm.register("LoginFrame", LoginFrame)
    fm.register("DashboardFrame", DashboardFrame)
    fm.register("UsersFrame", UsersFrame)
    fm.register("ClientsFrame", ClientsFrame)
    fm.register("PropertiesFrame", PropertiesFrame)
    fm.register("LoteosFrame", LoteosFrame)

    fm.push("LoginFrame")
    root.mainloop()
