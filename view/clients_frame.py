"""Frame de Clientes: listado y alta con validaciones simples."""
from __future__ import annotations

import tkinter as tk
from tkinter import ttk, messagebox
from typing import Optional

from core.frame_manager import FrameManager
from servicios.cliente_service import ClienteService
from view.components.toolbar import Toolbar


class ClientsFrame(ttk.Frame):
    def __init__(self, parent: tk.Widget, frame_manager: FrameManager) -> None:
        super().__init__(parent)
        self.frame_manager = frame_manager
        self.service = ClienteService()

        # Toolbar
        toolbar = Toolbar(self, on_back=self._go_back)
        toolbar.pack(fill=tk.X)

        # Main container
        main = ttk.Frame(self, padding=10)
        main.pack(fill=tk.BOTH, expand=True, padx=8, pady=8)
        main.columnconfigure(0, weight=1)
        main.rowconfigure(1, weight=1)

        # Formulario de alta
        form = ttk.LabelFrame(main, text="Nuevo Cliente")
        form.grid(column=0, row=0, sticky="ew", padx=5, pady=5)
        for i in range(4):
            form.columnconfigure(i, weight=1)

        self.nombre_var = tk.StringVar()
        self.dni_var = tk.StringVar()
        self.cuit_var = tk.StringVar()
        self.telefono_var = tk.StringVar()
        self.mail_var = tk.StringVar()
        self.direccion_var = tk.StringVar()

        # Primera fila
        ttk.Label(form, text="Nombre*:").grid(column=0, row=0, sticky="e", padx=4, pady=4)
        ttk.Entry(form, textvariable=self.nombre_var).grid(column=1, row=0, sticky="ew", padx=4, pady=4)
        ttk.Label(form, text="DNI:").grid(column=2, row=0, sticky="e", padx=4, pady=4)
        ttk.Entry(form, textvariable=self.dni_var).grid(column=3, row=0, sticky="ew", padx=4, pady=4)

        # Segunda fila
        ttk.Label(form, text="CUIT:").grid(column=0, row=1, sticky="e", padx=4, pady=4)
        ttk.Entry(form, textvariable=self.cuit_var).grid(column=1, row=1, sticky="ew", padx=4, pady=4)
        ttk.Label(form, text="Teléfono:").grid(column=2, row=1, sticky="e", padx=4, pady=4)
        ttk.Entry(form, textvariable=self.telefono_var).grid(column=3, row=1, sticky="ew", padx=4, pady=4)

        # Tercera fila
        ttk.Label(form, text="Mail:").grid(column=0, row=2, sticky="e", padx=4, pady=4)
        ttk.Entry(form, textvariable=self.mail_var).grid(column=1, row=2, sticky="ew", padx=4, pady=4)
        ttk.Label(form, text="Dirección:").grid(column=2, row=2, sticky="e", padx=4, pady=4)
        ttk.Entry(form, textvariable=self.direccion_var).grid(column=3, row=2, sticky="ew", padx=4, pady=4)

        ttk.Button(form, text="Agregar", command=self._agregar_cliente).grid(column=0, row=3, columnspan=4, sticky="ew", padx=4, pady=6)

        # Listado
        list_frame = ttk.LabelFrame(main, text="Clientes")
        list_frame.grid(column=0, row=1, sticky="nsew", padx=5, pady=5)
        list_frame.columnconfigure(0, weight=1)
        list_frame.rowconfigure(0, weight=1)

        cols = ("id", "nombre", "dni", "cuit", "telefono", "mail", "direccion", "is_active", "created_at")
        self.tree = ttk.Treeview(list_frame, columns=cols, show="headings", selectmode="browse")
        for c in cols:
            self.tree.heading(c, text=c)
            self.tree.column(c, width=120, anchor="center")
            try:
                self.tree.column(c, stretch=True)
            except Exception:
                pass
        self.tree.column("nombre", width=160, anchor="w")
        self.tree.column("direccion", width=200, anchor="w")
        self.tree.column("created_at", width=180, anchor="center")

        vsb = ttk.Scrollbar(list_frame, orient="vertical", command=self.tree.yview)
        hsb = ttk.Scrollbar(list_frame, orient="horizontal", command=self.tree.xview)
        self.tree.configure(yscrollcommand=vsb.set, xscrollcommand=hsb.set)
        self.tree.grid(column=0, row=0, sticky="nsew")
        vsb.grid(column=1, row=0, sticky="ns")
        hsb.grid(column=0, row=1, sticky="ew")
        try:
            self.tree.tag_configure("odd", background="#f7f7f7")
            self.tree.tag_configure("even", background="#ffffff")
        except Exception:
            pass

    def on_show(self) -> None:
        self._refresh_list()

    def _go_back(self) -> None:
        self.frame_manager.pop()

    def _refresh_list(self) -> None:
        for i in self.tree.get_children():
            self.tree.delete(i)
        for idx, c in enumerate(self.service.list_clientes()):
            self.tree.insert(
                "",
                tk.END,
                values=(
                    c.id,
                    c.nombre,
                    c.dni or "",
                    c.cuit or "",
                    c.telefono or "",
                    c.mail or "",
                    c.direccion or "",
                    int(c.is_active),
                    c.created_at,
                ),
                tags=("odd" if idx % 2 else "even",),
            )

    def _agregar_cliente(self) -> None:
        nombre = self.nombre_var.get().strip()
        dni = self.dni_var.get().strip() or None
        cuit = self.cuit_var.get().strip() or None
        telefono = self.telefono_var.get().strip() or None
        mail = self.mail_var.get().strip() or None
        direccion = self.direccion_var.get().strip() or None

        if not nombre:
            messagebox.showerror("Error", "El nombre es obligatorio")
            return

        try:
            cliente = self.service.create_cliente(
                nombre=nombre,
                dni=dni,
                cuit=cuit,
                telefono=telefono,
                mail=mail,
                direccion=direccion,
            )
            # Si se previno duplicado, simplemente se devuelve el existente; refrescamos igual
            self._refresh_list()
            # No limpiar para preservar estado; el usuario puede modificar/seguir cargando
        except ValueError as exc:
            messagebox.showerror("Error", str(exc))
        except Exception as exc:
            messagebox.showerror("Error", f"No se pudo crear cliente: {exc}")
