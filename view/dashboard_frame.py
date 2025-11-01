"""Frame de Dashboard."""
from __future__ import annotations

import tkinter as tk
from tkinter import ttk
from typing import Optional

from core.frame_manager import FrameManager
from entidades.user import User


class DashboardFrame(ttk.Frame):
    def __init__(self, parent: tk.Widget, frame_manager: FrameManager) -> None:
        super().__init__(parent)
        self.frame_manager = frame_manager
        self.current_user: Optional[User] = None

        self.columnconfigure(0, weight=1)
        container = ttk.Frame(self, padding=16)
        container.grid(column=0, row=0, padx=16, pady=16, sticky="nsew")
        container.columnconfigure(0, weight=1)

        self.lbl_welcome = ttk.Label(container, text="Bienvenido", style="Title.TLabel")
        self.lbl_welcome.grid(column=0, row=0, sticky="w", pady=(0, 10))

        self.btn_users = ttk.Button(
            container,
            text="Usuarios",
            command=lambda: self.frame_manager.push("UsersFrame", current_user=self.current_user),
        )
        self.btn_users.grid(column=0, row=1, sticky="w", pady=4)

        btn_clients = ttk.Button(container, text="Clientes", command=lambda: self.frame_manager.push("ClientsFrame"))
        btn_clients.grid(column=0, row=2, sticky="w", pady=4)

        btn_props = ttk.Button(
            container,
            text="Propiedades",
            command=lambda: self.frame_manager.push("PropertiesFrame"),
        )
        btn_props.grid(column=0, row=3, sticky="w", pady=4)

        btn_loteos = ttk.Button(
            container,
            text="Loteos",
            command=lambda: self.frame_manager.push("LoteosFrame"),
        )
        btn_loteos.grid(column=0, row=4, sticky="w", pady=4)

        btn_logout = ttk.Button(container, text="Salir", command=self._logout)
        btn_logout.grid(column=0, row=5, sticky="w", pady=10)

    def on_show(self, user: Optional[User] = None) -> None:
        if user is not None:
            self.current_user = user
        if self.current_user is not None:
            self.lbl_welcome.config(text=f"Bienvenido, {self.current_user.username}")
            # Renombrar botón según rol
            try:
                if (self.current_user.role or "user").lower() == "admin":
                    self.btn_users.config(text="Usuarios")
                else:
                    self.btn_users.config(text="Mi Perfil")
            except Exception:
                pass
        # Ajustar ventana a tamaño de trabajo y permitir redimensionar
        root = self.frame_manager.root
        try:
            root.resizable(True, True)
        except Exception:
            pass
        self._center_window(900, 600)
        try:
            root.minsize(800, 500)
        except Exception:
            pass

    def _center_window(self, width: int, height: int) -> None:
        root = self.frame_manager.root
        root.update_idletasks()
        sw = root.winfo_screenwidth()
        sh = root.winfo_screenheight()
        x = int((sw - width) / 2)
        y = int((sh - height) / 2)
        root.geometry(f"{width}x{height}+{x}+{y}")

    def _logout(self) -> None:
        # Volver al Login: hacer pop hasta no poder más, luego mostrar Login
        while self.frame_manager.pop():
            pass
        self.frame_manager.push("LoginFrame")
