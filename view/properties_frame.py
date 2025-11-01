"""Frame de Propiedades: Notebook con Viviendas, Locales y Terrenos.

Incluye formularios de alta simples y listados por cada tipo.
"""
from __future__ import annotations

import tkinter as tk
from tkinter import ttk, messagebox

from core.frame_manager import FrameManager
from servicios.vivienda_service import ViviendaService
from servicios.local_comercial_service import LocalComercialService
from servicios.terreno_service import TerrenoService
from servicios.loteo_service import LoteoService
from view.components.toolbar import Toolbar


class PropertiesFrame(ttk.Frame):
    def __init__(self, parent: tk.Widget, frame_manager: FrameManager) -> None:
        super().__init__(parent)
        self.frame_manager = frame_manager

        # Servicios
        self.viv_srv = ViviendaService()
        self.loc_srv = LocalComercialService()
        self.ter_srv = TerrenoService()
        self.lot_srv = LoteoService()

        # Toolbar
        toolbar = Toolbar(self, on_back=self._go_back)
        toolbar.pack(fill=tk.X)

        # Contenedor principal
        main = ttk.Frame(self, padding=10)
        main.pack(fill=tk.BOTH, expand=True)

        # Formulario unificado
        self._build_unified_form(main)

        # Notebook con 3 tabs (solo listados)
        nb = ttk.Notebook(main)
        nb.pack(fill=tk.BOTH, expand=True, padx=0, pady=(10, 0))

        self.tab_viv = ttk.Frame(nb)
        self.tab_loc = ttk.Frame(nb)
        self.tab_ter = ttk.Frame(nb)
        nb.add(self.tab_viv, text="Viviendas")
        nb.add(self.tab_loc, text="Locales")
        nb.add(self.tab_ter, text="Terrenos")

        # Construir listados
        self._build_viviendas(self.tab_viv)
        self._build_locales(self.tab_loc)
        self._build_terrenos(self.tab_ter)

    def on_show(self) -> None:
        # Refrescar opciones de loteos por si hubo cambios
        try:
            self._reload_loteos()
        except Exception:
            pass
        self._refresh_viviendas()
        self._refresh_locales()
        self._refresh_terrenos()

    # --- Navegación ---
    def _go_back(self) -> None:
        self.frame_manager.pop()

    # --- Viviendas ---
    def _build_viviendas(self, container: ttk.Frame) -> None:
        container.columnconfigure(0, weight=1)
        container.rowconfigure(0, weight=1)

        # Listado
        list_frame = ttk.LabelFrame(container, text="Viviendas")
        list_frame.grid(column=0, row=0, sticky="nsew", padx=5, pady=5)
        list_frame.columnconfigure(0, weight=1)
        list_frame.rowconfigure(0, weight=1)

        cols = (
            "id",
            "nomenclatura",
            "direccion",
            "superficie",
            "estado",
            "tipoOperacion",
            "ambientes",
            "banos",
            "cochera",
            "antiguedad",
            "estadoFisico",
        )
        self.viv_tree = ttk.Treeview(list_frame, columns=cols, show="headings", selectmode="browse")
        for c in cols:
            self.viv_tree.heading(c, text=c)
            self.viv_tree.column(c, width=120, anchor="center", stretch=False)
        # Permitir que algunas columnas se estiren para aprovechar ancho,
        # manteniendo el scroll horizontal cuando haga falta
        self.viv_tree.column("nomenclatura", width=160, anchor="w", stretch=True)
        self.viv_tree.column("direccion", width=240, anchor="w", stretch=True)
        vsb = ttk.Scrollbar(list_frame, orient="vertical", command=self.viv_tree.yview)
        hsb = ttk.Scrollbar(list_frame, orient="horizontal", command=self.viv_tree.xview)
        self.viv_tree.configure(yscrollcommand=vsb.set, xscrollcommand=hsb.set)
        self.viv_tree.grid(column=0, row=0, sticky="nsew")
        vsb.grid(column=1, row=0, sticky="ns")
        hsb.grid(column=0, row=2, sticky="ew")
        # Zebra rows
        try:
            self.viv_tree.tag_configure("odd", background="#f7f7f7")
            self.viv_tree.tag_configure("even", background="#ffffff")
        except Exception:
            pass
        # Acciones
        btns = ttk.Frame(list_frame)
        btns.grid(column=0, row=1, columnspan=2, sticky="ew", pady=(8, 0))
        for i in range(2):
            btns.columnconfigure(i, weight=1)
        ttk.Button(btns, text="Editar seleccionado", command=self._editar_vivienda).grid(column=0, row=0, sticky="ew", padx=4)
        ttk.Button(btns, text="Eliminar seleccionado", command=self._eliminar_vivienda).grid(column=1, row=0, sticky="ew", padx=4)

    def _refresh_viviendas(self) -> None:
        for i in self.viv_tree.get_children():
            self.viv_tree.delete(i)
        for idx, v in enumerate(self.viv_srv.list_viviendas()):
            self.viv_tree.insert(
                "",
                tk.END,
                values=(
                    v.id,
                    v.nomenclatura,
                    v.direccion,
                    v.superficie,
                    v.estado,
                    getattr(v, "tipoOperacion", ""),
                    v.ambientes,
                    v.banos,
                    int(bool(v.cochera)),
                    v.antiguedad,
                    v.estadoFisico,
                ),
                tags=(("odd" if idx % 2 else "even"),),
            )
        # El alta se maneja desde el formulario unificado

    # --- Locales ---
    def _build_locales(self, container: ttk.Frame) -> None:
        container.columnconfigure(0, weight=1)
        container.rowconfigure(0, weight=1)

        list_frame = ttk.LabelFrame(container, text="Locales Comerciales")
        list_frame.grid(column=0, row=0, sticky="nsew", padx=5, pady=5)
        list_frame.columnconfigure(0, weight=1)
        list_frame.rowconfigure(0, weight=1)

        cols = (
            "id",
            "nomenclatura",
            "direccion",
            "superficie",
            "estado",
            "superficieCubierta",
            "rubro",
            "tipoOperacion",
        )
        self.loc_tree = ttk.Treeview(list_frame, columns=cols, show="headings", selectmode="browse")
        for c in cols:
            self.loc_tree.heading(c, text=c)
            self.loc_tree.column(c, width=120, anchor="center", stretch=False)
        self.loc_tree.column("nomenclatura", width=160, anchor="w", stretch=True)
        self.loc_tree.column("direccion", width=240, anchor="w", stretch=True)
        vsb = ttk.Scrollbar(list_frame, orient="vertical", command=self.loc_tree.yview)
        hsb = ttk.Scrollbar(list_frame, orient="horizontal", command=self.loc_tree.xview)
        self.loc_tree.configure(yscrollcommand=vsb.set, xscrollcommand=hsb.set)
        self.loc_tree.grid(column=0, row=0, sticky="nsew")
        vsb.grid(column=1, row=0, sticky="ns")
        hsb.grid(column=0, row=2, sticky="ew")
        try:
            self.loc_tree.tag_configure("odd", background="#f7f7f7")
            self.loc_tree.tag_configure("even", background="#ffffff")
        except Exception:
            pass
        btns2 = ttk.Frame(list_frame)
        btns2.grid(column=0, row=1, columnspan=2, sticky="ew", pady=(8, 0))
        for i in range(2):
            btns2.columnconfigure(i, weight=1)
        ttk.Button(btns2, text="Editar seleccionado", command=self._editar_local).grid(column=0, row=0, sticky="ew", padx=4)
        ttk.Button(btns2, text="Eliminar seleccionado", command=self._eliminar_local).grid(column=1, row=0, sticky="ew", padx=4)

    def _refresh_locales(self) -> None:
        for i in self.loc_tree.get_children():
            self.loc_tree.delete(i)
        for idx, l in enumerate(self.loc_srv.list_locales()):
            self.loc_tree.insert(
                "",
                tk.END,
                values=(
                    l.id,
                    l.nomenclatura,
                    l.direccion,
                    l.superficie,
                    l.estado,
                    l.superficieCubierta,
                    l.rubro,
                    getattr(l, "tipoOperacion", ""),
                ),
                tags=(("odd" if idx % 2 else "even"),),
            )
        # El alta se maneja desde el formulario unificado

    # --- Terrenos ---
    def _build_terrenos(self, container: ttk.Frame) -> None:
        container.columnconfigure(0, weight=1)
        container.rowconfigure(0, weight=1)

        list_frame = ttk.LabelFrame(container, text="Terrenos")
        list_frame.grid(column=0, row=0, sticky="nsew", padx=5, pady=5)
        list_frame.columnconfigure(0, weight=1)
        list_frame.rowconfigure(0, weight=1)

        cols = (
            "id",
            "nomenclatura",
            "direccion",
            "superficie",
            "estado",
            "numeroLote",
            "manzana",
            "orientacion",
            "precioBase",
            "loteo",
        )
        self.ter_tree = ttk.Treeview(list_frame, columns=cols, show="headings", selectmode="browse")
        for c in cols:
            self.ter_tree.heading(c, text=c)
            self.ter_tree.column(c, width=120, anchor="center", stretch=False)
        self.ter_tree.column("nomenclatura", width=160, anchor="w", stretch=True)
        self.ter_tree.column("direccion", width=240, anchor="w", stretch=True)
        vsb = ttk.Scrollbar(list_frame, orient="vertical", command=self.ter_tree.yview)
        hsb = ttk.Scrollbar(list_frame, orient="horizontal", command=self.ter_tree.xview)
        self.ter_tree.configure(yscrollcommand=vsb.set, xscrollcommand=hsb.set)
        self.ter_tree.grid(column=0, row=0, sticky="nsew")
        vsb.grid(column=1, row=0, sticky="ns")
        hsb.grid(column=0, row=2, sticky="ew")
        try:
            self.ter_tree.tag_configure("odd", background="#f7f7f7")
            self.ter_tree.tag_configure("even", background="#ffffff")
        except Exception:
            pass
        btns3 = ttk.Frame(list_frame)
        btns3.grid(column=0, row=1, columnspan=2, sticky="ew", pady=(8, 0))
        for i in range(2):
            btns3.columnconfigure(i, weight=1)
        ttk.Button(btns3, text="Editar seleccionado", command=self._editar_terreno).grid(column=0, row=0, sticky="ew", padx=4)
        ttk.Button(btns3, text="Eliminar seleccionado", command=self._eliminar_terreno).grid(column=1, row=0, sticky="ew", padx=4)

    def _refresh_terrenos(self) -> None:
        for i in self.ter_tree.get_children():
            self.ter_tree.delete(i)
        # Obtener nombres de loteo para mapear id -> nombre
        try:
            lot_map = {int(l.id): getattr(l, "nombre", "") for l in self.lot_srv.list_loteos() if l.id is not None}
        except Exception:
            lot_map = {}
        for idx, t in enumerate(self.ter_srv.list_terrenos()):
            lot_name = ""
            try:
                if getattr(t, "loteo_id", None):
                    lot_name = lot_map.get(int(t.loteo_id), "")
            except Exception:
                lot_name = ""
            self.ter_tree.insert(
                "",
                tk.END,
                values=(
                    t.id,
                    t.nomenclatura,
                    t.direccion,
                    t.superficie,
                    t.estado,
                    t.numeroLote,
                    t.manzana,
                    t.orientacion,
                    t.precioBase,
                    lot_name,
                ),
                tags=(("odd" if idx % 2 else "even"),),
            )

        # El alta se maneja desde el formulario unificado

    # --- Formulario unificado ---
    def _build_unified_form(self, parent: ttk.Frame) -> None:
        form = ttk.LabelFrame(parent, text="Nueva Propiedad")
        form.pack(fill=tk.X)
        for i in range(8):
            form.columnconfigure(i, weight=1)

        # Variables comunes
        self.tipo_prop_var = tk.StringVar(value="Vivienda")
        self.nom_var = tk.StringVar()
        self.dir_var = tk.StringVar()
        self.sup_var = tk.StringVar()
        self.est_var = tk.StringVar(value="disponible")
        self.op_var = tk.StringVar(value="venta")
        # Estado de edición
        self._edit_id: int | None = None
        self._edit_type: str | None = None

        ttk.Label(form, text="Tipo Propiedad:").grid(column=0, row=0, sticky="e", padx=4, pady=4)
        self.tipo_cb = ttk.Combobox(
            form,
            textvariable=self.tipo_prop_var,
            values=["Vivienda", "Local", "Terreno"],
            state="readonly",
        )
        self.tipo_cb.grid(column=1, row=0, sticky="ew", padx=4, pady=4)
        self.tipo_cb.bind("<<ComboboxSelected>>", lambda e: self._on_tipo_prop_changed())

        ttk.Label(form, text="Nomenclatura*:").grid(column=2, row=0, sticky="e", padx=4, pady=4)
        ttk.Entry(form, textvariable=self.nom_var).grid(column=3, row=0, sticky="ew", padx=4, pady=4)
        ttk.Label(form, text="Dirección*:").grid(column=4, row=0, sticky="e", padx=4, pady=4)
        ttk.Entry(form, textvariable=self.dir_var).grid(column=5, row=0, sticky="ew", padx=4, pady=4)
        ttk.Label(form, text="Superficie*:").grid(column=6, row=0, sticky="e", padx=4, pady=4)
        ttk.Entry(form, textvariable=self.sup_var).grid(column=7, row=0, sticky="ew", padx=4, pady=4)

        ttk.Label(form, text="Estado*:").grid(column=0, row=1, sticky="e", padx=4, pady=4)
        ttk.Entry(form, textvariable=self.est_var).grid(column=1, row=1, sticky="ew", padx=4, pady=4)
        ttk.Label(form, text="Tipo Operación:").grid(column=2, row=1, sticky="e", padx=4, pady=4)
        self.op_cb = ttk.Combobox(form, textvariable=self.op_var, values=["venta", "alquiler"], state="readonly")
        self.op_cb.grid(column=3, row=1, sticky="ew", padx=4, pady=4)

        # Frame dinámico para campos específicos
        self.dynamic_frame = ttk.Frame(form)
        self.dynamic_frame.grid(column=0, row=2, columnspan=8, sticky="ew")
        for i in range(8):
            self.dynamic_frame.columnconfigure(i, weight=1)

        # Subframes por tipo
        self._build_dynamic_vivienda(self.dynamic_frame)
        self._build_dynamic_local(self.dynamic_frame)
        self._build_dynamic_terreno(self.dynamic_frame)
        self._on_tipo_prop_changed()

        # Botonera de acciones
        actions = ttk.Frame(form)
        actions.grid(column=0, row=3, columnspan=8, sticky="ew", padx=4, pady=8)
        for i in range(3):
            actions.columnconfigure(i, weight=1)
        self.btn_add = ttk.Button(actions, text="Agregar", command=self._agregar_propiedad)
        self.btn_add.grid(column=0, row=0, sticky="ew", padx=4)
        self.btn_save = ttk.Button(actions, text="Guardar cambios", command=self._guardar_propiedad, state="disabled")
        self.btn_save.grid(column=1, row=0, sticky="ew", padx=4)
        self.btn_cancel = ttk.Button(actions, text="Cancelar", command=self._cancelar_edicion, state="disabled")
        self.btn_cancel.grid(column=2, row=0, sticky="ew", padx=4)

    def _build_dynamic_vivienda(self, parent: ttk.Frame) -> None:
        self.viv_frame = ttk.Frame(parent)
        for i in range(8):
            self.viv_frame.columnconfigure(i, weight=1)
        self.viv_amb = tk.StringVar()
        self.viv_ban = tk.StringVar()
        self.viv_coch = tk.BooleanVar(value=False)
        self.viv_ant = tk.StringVar()
        self.viv_fis = tk.StringVar()

        ttk.Label(self.viv_frame, text="Ambientes*:").grid(column=0, row=0, sticky="e", padx=4, pady=4)
        ttk.Entry(self.viv_frame, textvariable=self.viv_amb).grid(column=1, row=0, sticky="ew", padx=4, pady=4)
        ttk.Label(self.viv_frame, text="Baños*:").grid(column=2, row=0, sticky="e", padx=4, pady=4)
        ttk.Entry(self.viv_frame, textvariable=self.viv_ban).grid(column=3, row=0, sticky="ew", padx=4, pady=4)
        ttk.Label(self.viv_frame, text="Cochera:").grid(column=4, row=0, sticky="e", padx=4, pady=4)
        ttk.Checkbutton(self.viv_frame, variable=self.viv_coch).grid(column=5, row=0, sticky="w", padx=4, pady=4)
        ttk.Label(self.viv_frame, text="Antigüedad*:").grid(column=6, row=0, sticky="e", padx=4, pady=4)
        ttk.Entry(self.viv_frame, textvariable=self.viv_ant).grid(column=7, row=0, sticky="ew", padx=4, pady=4)
        ttk.Label(self.viv_frame, text="Estado físico*:").grid(column=0, row=1, sticky="e", padx=4, pady=4)
        ttk.Entry(self.viv_frame, textvariable=self.viv_fis).grid(column=1, row=1, sticky="ew", padx=4, pady=4)

    def _build_dynamic_local(self, parent: ttk.Frame) -> None:
        self.loc_frame = ttk.Frame(parent)
        for i in range(8):
            self.loc_frame.columnconfigure(i, weight=1)
        self.loc_supc = tk.StringVar()
        self.loc_rubro = tk.StringVar()

        ttk.Label(self.loc_frame, text="Sup. Cubierta*:").grid(column=0, row=0, sticky="e", padx=4, pady=4)
        ttk.Entry(self.loc_frame, textvariable=self.loc_supc).grid(column=1, row=0, sticky="ew", padx=4, pady=4)
        ttk.Label(self.loc_frame, text="Rubro*:").grid(column=2, row=0, sticky="e", padx=4, pady=4)
        ttk.Entry(self.loc_frame, textvariable=self.loc_rubro).grid(column=3, row=0, sticky="ew", padx=4, pady=4)

    def _build_dynamic_terreno(self, parent: ttk.Frame) -> None:
        self.ter_frame = ttk.Frame(parent)
        for i in range(8):
            self.ter_frame.columnconfigure(i, weight=1)
        self.ter_lote = tk.StringVar()
        self.ter_manz = tk.StringVar()
        self.ter_ori = tk.StringVar()
        self.ter_prec = tk.StringVar()
        self.ter_loteo = tk.StringVar()

        ttk.Label(self.ter_frame, text="N° Lote*:").grid(column=0, row=0, sticky="e", padx=4, pady=4)
        ttk.Entry(self.ter_frame, textvariable=self.ter_lote).grid(column=1, row=0, sticky="ew", padx=4, pady=4)
        ttk.Label(self.ter_frame, text="Manzana*:").grid(column=2, row=0, sticky="e", padx=4, pady=4)
        ttk.Entry(self.ter_frame, textvariable=self.ter_manz).grid(column=3, row=0, sticky="ew", padx=4, pady=4)
        ttk.Label(self.ter_frame, text="Orientación*:").grid(column=4, row=0, sticky="e", padx=4, pady=4)
        ttk.Entry(self.ter_frame, textvariable=self.ter_ori).grid(column=5, row=0, sticky="ew", padx=4, pady=4)
        ttk.Label(self.ter_frame, text="Precio Base*:").grid(column=6, row=0, sticky="e", padx=4, pady=4)
        ttk.Entry(self.ter_frame, textvariable=self.ter_prec).grid(column=7, row=0, sticky="ew", padx=4, pady=4)
        ttk.Label(self.ter_frame, text="Loteo:").grid(column=0, row=1, sticky="e", padx=4, pady=4)
        self.cb_loteo = ttk.Combobox(self.ter_frame, textvariable=self.ter_loteo, state="readonly")
        self.cb_loteo.grid(column=1, row=1, sticky="ew", padx=4, pady=4)
        self._reload_loteos()

    def _reload_loteos(self) -> None:
        try:
            loteos = self.lot_srv.list_loteos()
            opciones = [f"{l.id} - {getattr(l, 'nombre', '')}" for l in loteos]
            self.cb_loteo.configure(values=opciones)
        except Exception:
            pass

    def _on_tipo_prop_changed(self) -> None:
        # Mostrar/ocultar subframes y ajustar tipoOperación
        tp = (self.tipo_prop_var.get() or "").strip()
        for f in (self.viv_frame, self.loc_frame, self.ter_frame):
            try:
                f.grid_forget()
            except Exception:
                pass
        if tp == "Vivienda":
            self.viv_frame.grid(column=0, row=0, columnspan=8, sticky="ew")
            self.op_cb.config(state="readonly", values=["venta", "alquiler"])
        elif tp == "Local":
            self.loc_frame.grid(column=0, row=0, columnspan=8, sticky="ew")
            self.op_cb.config(state="readonly", values=["venta", "alquiler"])
        else:
            self.ter_frame.grid(column=0, row=0, columnspan=8, sticky="ew")
            self.op_var.set("venta")
            self.op_cb.config(state="disabled", values=["venta"])  # terrenos solo venta

    def _agregar_propiedad(self) -> None:
        tp = (self.tipo_prop_var.get() or "").strip()
        try:
            sup = float(self.sup_var.get())
        except ValueError:
            messagebox.showerror("Error", "Superficie debe ser un número válido")
            return
        try:
            if tp == "Vivienda":
                amb = int(self.viv_amb.get())
                ban = int(self.viv_ban.get())
                ant = int(self.viv_ant.get())
                self.viv_srv.create_vivienda(
                    nomenclatura=self.nom_var.get(),
                    direccion=self.dir_var.get(),
                    superficie=sup,
                    estado=self.est_var.get(),
                    ambientes=amb,
                    banos=ban,
                    cochera=bool(self.viv_coch.get()),
                    antiguedad=ant,
                    estadoFisico=self.viv_fis.get(),
                    tipoOperacion=self.op_var.get(),
                )
                self._refresh_viviendas()
                self._limpiar_formulario()
            elif tp == "Local":
                supc = float(self.loc_supc.get())
                self.loc_srv.create_local(
                    nomenclatura=self.nom_var.get(),
                    direccion=self.dir_var.get(),
                    superficie=sup,
                    estado=self.est_var.get(),
                    superficieCubierta=supc,
                    rubro=self.loc_rubro.get(),
                    tipoOperacion=self.op_var.get(),
                )
                self._refresh_locales()
                self._limpiar_formulario()
            else:
                lote = int(self.ter_lote.get())
                precio = float(self.ter_prec.get())
                loteo_id = None
                if self.ter_loteo.get():
                    try:
                        loteo_id = int(self.ter_loteo.get().split("-", 1)[0].strip())
                    except Exception:
                        loteo_id = None
                self.ter_srv.create_terreno(
                    nomenclatura=self.nom_var.get(),
                    direccion=self.dir_var.get(),
                    superficie=sup,
                    estado=self.est_var.get(),
                    numeroLote=lote,
                    manzana=self.ter_manz.get(),
                    orientacion=self.ter_ori.get(),
                    precioBase=precio,
                    loteo_id=loteo_id,
                )
                self._refresh_terrenos()
                self._limpiar_formulario()
        except Exception as exc:
            messagebox.showerror("Error", f"No se pudo crear: {exc}")

    # --- Edición y eliminación ---
    def _enter_edit_mode(self, tipo: str, obj_id: int) -> None:
        self._edit_type = tipo
        self._edit_id = obj_id
        try:
            self.btn_add.config(state="disabled")
            self.btn_save.config(state="normal")
            self.btn_cancel.config(state="normal")
            # Bloquear cambio de tipo de propiedad durante edición
            if hasattr(self, "tipo_cb"):
                self.tipo_cb.config(state="disabled")
        except Exception:
            pass

    def _cancelar_edicion(self) -> None:
        self._edit_type = None
        self._edit_id = None
        try:
            self.btn_add.config(state="normal")
            self.btn_save.config(state="disabled")
            self.btn_cancel.config(state="disabled")
            if hasattr(self, "tipo_cb"):
                self.tipo_cb.config(state="readonly")
        except Exception:
            pass
        # Limpiar campos
        self._limpiar_formulario()

    def _guardar_propiedad(self) -> None:
        if not self._edit_type or self._edit_id is None:
            messagebox.showerror("Error", "No hay una propiedad en edición")
            return
        try:
            sup = float(self.sup_var.get())
        except ValueError:
            messagebox.showerror("Error", "Superficie debe ser un número válido")
            return
        try:
            if self._edit_type == "Vivienda":
                amb = int(self.viv_amb.get()) if self.viv_amb.get() else None
                ban = int(self.viv_ban.get()) if self.viv_ban.get() else None
                ant = int(self.viv_ant.get()) if self.viv_ant.get() else None
                self.viv_srv.update_vivienda(
                    self._edit_id,
                    nomenclatura=self.nom_var.get(),
                    direccion=self.dir_var.get(),
                    superficie=sup,
                    estado=self.est_var.get(),
                    ambientes=amb,  # type: ignore[arg-type]
                    banos=ban,  # type: ignore[arg-type]
                    cochera=bool(self.viv_coch.get()),
                    antiguedad=ant,  # type: ignore[arg-type]
                    estadoFisico=self.viv_fis.get(),
                    tipoOperacion=self.op_var.get(),
                )
                self._refresh_viviendas()
            elif self._edit_type == "Local":
                supc = float(self.loc_supc.get()) if self.loc_supc.get() else None
                self.loc_srv.update_local(
                    self._edit_id,
                    nomenclatura=self.nom_var.get(),
                    direccion=self.dir_var.get(),
                    superficie=sup,
                    estado=self.est_var.get(),
                    superficieCubierta=supc,  # type: ignore[arg-type]
                    rubro=self.loc_rubro.get(),
                    tipoOperacion=self.op_var.get(),
                )
                self._refresh_locales()
            else:
                lote = int(self.ter_lote.get()) if self.ter_lote.get() else None
                precio = float(self.ter_prec.get()) if self.ter_prec.get() else None
                loteo_id = None
                if self.ter_loteo.get():
                    try:
                        loteo_id = int(self.ter_loteo.get().split("-", 1)[0].strip())
                    except Exception:
                        loteo_id = None
                self.ter_srv.update_terreno(
                    self._edit_id,
                    nomenclatura=self.nom_var.get(),
                    direccion=self.dir_var.get(),
                    superficie=sup,
                    estado=self.est_var.get(),
                    numeroLote=lote,  # type: ignore[arg-type]
                    manzana=self.ter_manz.get(),
                    orientacion=self.ter_ori.get(),
                    precioBase=precio,  # type: ignore[arg-type]
                    loteo_id=loteo_id,
                )
                self._refresh_terrenos()
                self._cancelar_edicion()
                self._limpiar_formulario()
        except Exception as exc:
            messagebox.showerror("Error", f"No se pudo guardar: {exc}")

    def _limpiar_formulario(self) -> None:
        """Resetea campos pero conserva el tipo seleccionado."""
        try:
            tp_actual = self.tipo_prop_var.get()
            self.nom_var.set("")
            self.dir_var.set("")
            self.sup_var.set("")
            self.est_var.set("disponible")
            # Mantener la operación elegida; para Terreno se ajusta abajo
            # Vivienda
            if hasattr(self, "viv_amb"):
                self.viv_amb.set("")
                self.viv_ban.set("")
                self.viv_coch.set(False)
                self.viv_ant.set("")
                self.viv_fis.set("")
            # Local
            if hasattr(self, "loc_supc"):
                self.loc_supc.set("")
                self.loc_rubro.set("")
            # Terreno
            if hasattr(self, "ter_lote"):
                self.ter_lote.set("")
                self.ter_manz.set("")
                self.ter_ori.set("")
                self.ter_prec.set("")
            # Re-aplicar lógica de UI según tipo actual
            if tp_actual == "Terreno":
                self.op_var.set("venta")
            self._on_tipo_prop_changed()
        except Exception:
            pass

    def _editar_vivienda(self) -> None:
        sel = self.viv_tree.selection()
        if not sel:
            messagebox.showerror("Error", "Seleccione una vivienda")
            return
        values = self.viv_tree.item(sel[0], "values")
        vid = int(values[0])
        v = self.viv_srv.get_vivienda(vid)
        if not v:
            messagebox.showerror("Error", "No se pudo obtener la vivienda")
            return
        self.tipo_prop_var.set("Vivienda")
        self._on_tipo_prop_changed()
        self.nom_var.set(v.nomenclatura)
        self.dir_var.set(v.direccion)
        self.sup_var.set(str(v.superficie))
        self.est_var.set(v.estado)
        self.op_var.set(getattr(v, "tipoOperacion", "venta"))
        self.viv_amb.set(str(v.ambientes))
        self.viv_ban.set(str(v.banos))
        self.viv_coch.set(bool(v.cochera))
        self.viv_ant.set(str(v.antiguedad))
        self.viv_fis.set(v.estadoFisico)
        self._enter_edit_mode("Vivienda", vid)

    def _eliminar_vivienda(self) -> None:
        sel = self.viv_tree.selection()
        if not sel:
            messagebox.showerror("Error", "Seleccione una vivienda")
            return
        values = self.viv_tree.item(sel[0], "values")
        vid = int(values[0])
        if not messagebox.askyesno("Confirmar", "¿Eliminar la vivienda seleccionada?"):
            return
        try:
            if self.viv_srv.delete_vivienda(vid):
                self._refresh_viviendas()
                if self._edit_type == "Vivienda" and self._edit_id == vid:
                    self._cancelar_edicion()
        except Exception as exc:
            messagebox.showerror("Error", f"No se pudo eliminar: {exc}")

    def _editar_local(self) -> None:
        sel = self.loc_tree.selection()
        if not sel:
            messagebox.showerror("Error", "Seleccione un local")
            return
        values = self.loc_tree.item(sel[0], "values")
        lid = int(values[0])
        l = self.loc_srv.get_local(lid)
        if not l:
            messagebox.showerror("Error", "No se pudo obtener el local")
            return
        self.tipo_prop_var.set("Local")
        self._on_tipo_prop_changed()
        self.nom_var.set(l.nomenclatura)
        self.dir_var.set(l.direccion)
        self.sup_var.set(str(l.superficie))
        self.est_var.set(l.estado)
        self.op_var.set(getattr(l, "tipoOperacion", "venta"))
        self.loc_supc.set(str(l.superficieCubierta))
        self.loc_rubro.set(l.rubro)
        self._enter_edit_mode("Local", lid)

    def _eliminar_local(self) -> None:
        sel = self.loc_tree.selection()
        if not sel:
            messagebox.showerror("Error", "Seleccione un local")
            return
        values = self.loc_tree.item(sel[0], "values")
        lid = int(values[0])
        if not messagebox.askyesno("Confirmar", "¿Eliminar el local seleccionado?"):
            return
        try:
            if self.loc_srv.delete_local(lid):
                self._refresh_locales()
                if self._edit_type == "Local" and self._edit_id == lid:
                    self._cancelar_edicion()
        except Exception as exc:
            messagebox.showerror("Error", f"No se pudo eliminar: {exc}")

    def _editar_terreno(self) -> None:
        sel = self.ter_tree.selection()
        if not sel:
            messagebox.showerror("Error", "Seleccione un terreno")
            return
        values = self.ter_tree.item(sel[0], "values")
        tid = int(values[0])
        t = self.ter_srv.get_terreno(tid)
        if not t:
            messagebox.showerror("Error", "No se pudo obtener el terreno")
            return
        self.tipo_prop_var.set("Terreno")
        self._on_tipo_prop_changed()
        self.nom_var.set(t.nomenclatura)
        self.dir_var.set(t.direccion)
        self.sup_var.set(str(t.superficie))
        self.est_var.set(t.estado)
        self.op_var.set("venta")
        self.ter_lote.set(str(t.numeroLote))
        self.ter_manz.set(t.manzana)
        self.ter_ori.set(t.orientacion)
        self.ter_prec.set(str(t.precioBase))
        # Preseleccionar loteo en combo si está definido
        try:
            lid = getattr(t, "loteo_id", None)
            if lid:
                lot = self.lot_srv.get_loteo(int(lid))
                if lot:
                    nombre = getattr(lot, "nombre", "")
                    self.ter_loteo.set(f"{lot.id} - {nombre}")
        except Exception:
            pass
        self._enter_edit_mode("Terreno", tid)

    def _eliminar_terreno(self) -> None:
        sel = self.ter_tree.selection()
        if not sel:
            messagebox.showerror("Error", "Seleccione un terreno")
            return
        values = self.ter_tree.item(sel[0], "values")
        tid = int(values[0])
        if not messagebox.askyesno("Confirmar", "¿Eliminar el terreno seleccionado?"):
            return
        try:
            if self.ter_srv.delete_terreno(tid):
                self._refresh_terrenos()
                if self._edit_type == "Terreno" and self._edit_id == tid:
                    self._cancelar_edicion()
        except Exception as exc:
            messagebox.showerror("Error", f"No se pudo eliminar: {exc}")
