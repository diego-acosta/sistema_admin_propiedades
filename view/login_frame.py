"""Frame de Login."""
from __future__ import annotations

import tkinter as tk
from tkinter import ttk, messagebox
from typing import Optional

from core.frame_manager import FrameManager
from servicios import auth_service


class LoginFrame(ttk.Frame):
    def __init__(self, parent: tk.Widget, frame_manager: FrameManager) -> None:
        super().__init__(parent)
        self.frame_manager = frame_manager

        self.columnconfigure(0, weight=1)
        outer = ttk.Frame(self, padding=10)
        outer.pack(fill=tk.BOTH, expand=True)

        container = ttk.Frame(outer, padding=16)
        # Centrar el contenedor en el Frame de Login
        container.place(relx=0.5, rely=0.5, anchor="center")
        container.configure(borderwidth=1)
        try:
            container.configure(relief="solid")
        except Exception:
            pass

        title = ttk.Label(container, text="Iniciar sesión", style="Title.TLabel")
        title.grid(column=0, row=0, columnspan=2, pady=(0, 10), sticky="n")

        ttk.Label(container, text="Usuario:").grid(column=0, row=1, sticky="e", pady=4)
        self.username_var = tk.StringVar()
        ent_user = ttk.Entry(container, textvariable=self.username_var)
        ent_user.grid(column=1, row=1, sticky="ew", pady=4)

        ttk.Label(container, text="Contraseña:").grid(column=0, row=2, sticky="e", pady=4)
        self.password_var = tk.StringVar()
        ent_pwd = ttk.Entry(container, textvariable=self.password_var, show="*")
        ent_pwd.grid(column=1, row=2, sticky="ew", pady=4)

        container.columnconfigure(1, weight=1)

        btn_login = ttk.Button(container, text="Ingresar", command=self._do_login)
        btn_login.grid(column=0, row=3, columnspan=2, sticky="ew", pady=(12, 0))

        self.bind("<Return>", lambda e: self._do_login())

    def on_show(self) -> None:  # hook opcional
        # Configurar ventana como splash: pequeña, centrada y no redimensionable
        root = self.frame_manager.root
        try:
            root.resizable(False, False)
        except Exception:
            pass
        self._center_window(420, 300)
        try:
            root.minsize(360, 260)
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

    def _do_login(self) -> None:
        username = self.username_var.get().strip()
        password = self.password_var.get()
        if not username or not password:
            messagebox.showerror("Error", "Usuario y contraseña son obligatorios")
            return
        user = auth_service.login(username, password)
        if user is None:
            messagebox.showerror("Error", "Credenciales inválidas")
            return
        self.frame_manager.push("DashboardFrame", user=user)
