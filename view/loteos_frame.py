"""Frame de Loteos: alta, listado, edición y eliminación."""
from __future__ import annotations

import tkinter as tk
from tkinter import ttk, messagebox

from core.frame_manager import FrameManager
from servicios.loteo_service import LoteoService
from view.components.toolbar import Toolbar


class LoteosFrame(ttk.Frame):
    def __init__(self, parent: tk.Widget, frame_manager: FrameManager) -> None:
        super().__init__(parent)
        self.frame_manager = frame_manager
        self.service = LoteoService()

        # Toolbar
        Toolbar(self, on_back=self._go_back).pack(fill=tk.X)

        main = ttk.Frame(self, padding=10)
        main.pack(fill=tk.BOTH, expand=True)
        main.columnconfigure(0, weight=1)
        main.rowconfigure(1, weight=1)

        # Alta
        form = ttk.LabelFrame(main, text="Nuevo Loteo")
        form.grid(column=0, row=0, sticky="ew", padx=5, pady=5)
        for i in range(8):
            form.columnconfigure(i, weight=1)

        self.nombre_var = tk.StringVar()
        self.ubic_var = tk.StringVar()
        self.estado_var = tk.StringVar()
        self.agua_var = tk.BooleanVar(value=True)
        self.luz_var = tk.BooleanVar(value=True)
        self.gas_var = tk.BooleanVar(value=False)
        self.cloacas_var = tk.BooleanVar(value=False)

        ttk.Label(form, text="Nombre*:").grid(column=0, row=0, sticky="e", padx=4, pady=4)
        ttk.Entry(form, textvariable=self.nombre_var).grid(column=1, row=0, sticky="ew", padx=4, pady=4)
        ttk.Label(form, text="Ubicación*:").grid(column=2, row=0, sticky="e", padx=4, pady=4)
        ttk.Entry(form, textvariable=self.ubic_var).grid(column=3, row=0, sticky="ew", padx=4, pady=4)
        ttk.Label(form, text="Estado*:").grid(column=4, row=0, sticky="e", padx=4, pady=4)
        ttk.Entry(form, textvariable=self.estado_var).grid(column=5, row=0, sticky="ew", padx=4, pady=4)

        ttk.Checkbutton(form, text="Agua", variable=self.agua_var).grid(column=0, row=1, sticky="w", padx=4, pady=4)
        ttk.Checkbutton(form, text="Luz", variable=self.luz_var).grid(column=1, row=1, sticky="w", padx=4, pady=4)
        ttk.Checkbutton(form, text="Gas", variable=self.gas_var).grid(column=2, row=1, sticky="w", padx=4, pady=4)
        ttk.Checkbutton(form, text="Cloacas", variable=self.cloacas_var).grid(column=3, row=1, sticky="w", padx=4, pady=4)

        ttk.Button(form, text="Agregar", command=self._agregar).grid(column=6, row=1, columnspan=2, sticky="ew", padx=4, pady=4)

        # Listado
        list_frame = ttk.LabelFrame(main, text="Loteos")
        list_frame.grid(column=0, row=1, sticky="nsew", padx=5, pady=5)
        list_frame.columnconfigure(0, weight=1)
        list_frame.rowconfigure(0, weight=1)

        cols = ("id", "nombre", "ubicacion", "estado", "agua", "luz", "gas", "cloacas")
        self.tree = ttk.Treeview(list_frame, columns=cols, show="headings", selectmode="browse")
        for c in cols:
            self.tree.heading(c, text=c)
            self.tree.column(c, width=120, anchor="center")
            try:
                self.tree.column(c, stretch=True)
            except Exception:
                pass
        self.tree.column("nombre", width=160, anchor="w")
        self.tree.column("ubicacion", width=180, anchor="w")
        vsb = ttk.Scrollbar(list_frame, orient="vertical", command=self.tree.yview)
        hsb = ttk.Scrollbar(list_frame, orient="horizontal", command=self.tree.xview)
        self.tree.configure(yscrollcommand=vsb.set, xscrollcommand=hsb.set)
        self.tree.grid(column=0, row=0, sticky="nsew")
        vsb.grid(column=1, row=0, sticky="ns")
        hsb.grid(column=0, row=2, sticky="ew")
        try:
            self.tree.tag_configure("odd", background="#f7f7f7")
            self.tree.tag_configure("even", background="#ffffff")
        except Exception:
            pass

        btns = ttk.Frame(list_frame)
        btns.grid(column=0, row=1, columnspan=2, sticky="ew", pady=(8, 0))
        for i in range(3):
            btns.columnconfigure(i, weight=1)
        ttk.Button(btns, text="Editar", command=self._editar).grid(column=0, row=0, sticky="ew", padx=4)
        ttk.Button(btns, text="Guardar", command=self._guardar).grid(column=1, row=0, sticky="ew", padx=4)
        ttk.Button(btns, text="Eliminar", command=self._eliminar).grid(column=2, row=0, sticky="ew", padx=4)

        # Campos edición
        edit = ttk.LabelFrame(main, text="Edición Seleccionada")
        edit.grid(column=0, row=2, sticky="ew", padx=5, pady=5)
        for i in range(8):
            edit.columnconfigure(i, weight=1)
        self.e_id = tk.StringVar()
        self.e_nombre = tk.StringVar()
        self.e_ubic = tk.StringVar()
        self.e_estado = tk.StringVar()
        self.e_agua = tk.BooleanVar(value=True)
        self.e_luz = tk.BooleanVar(value=True)
        self.e_gas = tk.BooleanVar(value=False)
        self.e_cloacas = tk.BooleanVar(value=False)

        ttk.Label(edit, text="ID:").grid(column=0, row=0, sticky="e", padx=4, pady=4)
        ttk.Label(edit, textvariable=self.e_id).grid(column=1, row=0, sticky="w", padx=4, pady=4)
        ttk.Label(edit, text="Nombre:").grid(column=2, row=0, sticky="e", padx=4, pady=4)
        ttk.Entry(edit, textvariable=self.e_nombre).grid(column=3, row=0, sticky="ew", padx=4, pady=4)
        ttk.Label(edit, text="Ubicación:").grid(column=4, row=0, sticky="e", padx=4, pady=4)
        ttk.Entry(edit, textvariable=self.e_ubic).grid(column=5, row=0, sticky="ew", padx=4, pady=4)
        ttk.Label(edit, text="Estado:").grid(column=6, row=0, sticky="e", padx=4, pady=4)
        ttk.Entry(edit, textvariable=self.e_estado).grid(column=7, row=0, sticky="ew", padx=4, pady=4)

        ttk.Checkbutton(edit, text="Agua", variable=self.e_agua).grid(column=0, row=1, sticky="w", padx=4, pady=4)
        ttk.Checkbutton(edit, text="Luz", variable=self.e_luz).grid(column=1, row=1, sticky="w", padx=4, pady=4)
        ttk.Checkbutton(edit, text="Gas", variable=self.e_gas).grid(column=2, row=1, sticky="w", padx=4, pady=4)
        ttk.Checkbutton(edit, text="Cloacas", variable=self.e_cloacas).grid(column=3, row=1, sticky="w", padx=4, pady=4)

    def on_show(self) -> None:
        self._refresh()

    def _go_back(self) -> None:
        self.frame_manager.pop()

    def _refresh(self) -> None:
        for i in self.tree.get_children():
            self.tree.delete(i)
        for idx, l in enumerate(self.service.list_loteos()):
            self.tree.insert(
                "",
                tk.END,
                values=(l.id, l.nombre, l.ubicacion, l.estado, int(l.agua), int(l.luz), int(l.gas), int(l.cloacas)),
                tags=(("odd" if idx % 2 else "even"),),
            )

    def _agregar(self) -> None:
        nom = self.nombre_var.get().strip()
        ub = self.ubic_var.get().strip()
        es = self.estado_var.get().strip()
        if not nom or not ub or not es:
            messagebox.showerror("Error", "Nombre, Ubicación y Estado son obligatorios")
            return
        try:
            self.service.create_loteo(
                nombre=nom,
                ubicacion=ub,
                estado=es,
                agua=bool(self.agua_var.get()),
                luz=bool(self.luz_var.get()),
                gas=bool(self.gas_var.get()),
                cloacas=bool(self.cloacas_var.get()),
            )
            self._refresh()
            self._limpiar_form()
        except Exception as exc:
            messagebox.showerror("Error", f"No se pudo crear: {exc}")

    def _editar(self) -> None:
        sel = self.tree.selection()
        if not sel:
            messagebox.showerror("Error", "Seleccione un loteo")
            return
        vals = self.tree.item(sel[0], "values")
        self.e_id.set(str(vals[0]))
        self.e_nombre.set(str(vals[1]))
        self.e_ubic.set(str(vals[2]))
        self.e_estado.set(str(vals[3]))
        self.e_agua.set(bool(int(vals[4])))
        self.e_luz.set(bool(int(vals[5])))
        self.e_gas.set(bool(int(vals[6])))
        self.e_cloacas.set(bool(int(vals[7])))

    def _guardar(self) -> None:
        if not self.e_id.get():
            messagebox.showerror("Error", "No hay loteo en edición")
            return
        try:
            self.service.update_loteo(
                int(self.e_id.get()),
                nombre=self.e_nombre.get().strip() or None,
                ubicacion=self.e_ubic.get().strip() or None,
                estado=self.e_estado.get().strip() or None,
                agua=bool(self.e_agua.get()),
                luz=bool(self.e_luz.get()),
                gas=bool(self.e_gas.get()),
                cloacas=bool(self.e_cloacas.get()),
            )
            self._refresh()
            self._limpiar_edicion()
            try:
                sel = self.tree.selection()
                if sel:
                    self.tree.selection_remove(sel[0])
            except Exception:
                pass
        except Exception as exc:
            messagebox.showerror("Error", f"No se pudo guardar: {exc}")

    def _limpiar_form(self) -> None:
        """Limpia el formulario de alta."""
        try:
            self.nombre_var.set("")
            self.ubic_var.set("")
            self.estado_var.set("")
            self.agua_var.set(True)
            self.luz_var.set(True)
            self.gas_var.set(False)
            self.cloacas_var.set(False)
        except Exception:
            pass

    def _limpiar_edicion(self) -> None:
        """Limpia los controles de edición."""
        try:
            self.e_id.set("")
            self.e_nombre.set("")
            self.e_ubic.set("")
            self.e_estado.set("")
            self.e_agua.set(True)
            self.e_luz.set(True)
            self.e_gas.set(False)
            self.e_cloacas.set(False)
        except Exception:
            pass

    def _eliminar(self) -> None:
        sel = self.tree.selection()
        if not sel:
            messagebox.showerror("Error", "Seleccione un loteo")
            return
        vals = self.tree.item(sel[0], "values")
        lid = int(vals[0])
        if not messagebox.askyesno("Confirmar", "¿Eliminar el loteo seleccionado? Esto puede afectar terrenos asociados."):
            return
        try:
            ok = self.service.delete_loteo(lid)
            if ok:
                self._refresh()
        except Exception as exc:
            messagebox.showerror("Error", f"No se pudo eliminar: {exc}")
