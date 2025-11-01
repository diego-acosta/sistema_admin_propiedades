"""Frame de Usuarios: listado y alta simple."""
from __future__ import annotations

import tkinter as tk
from tkinter import ttk, messagebox

from core.frame_manager import FrameManager
from entidades.user import User
from servicios.user_service import UserService
from servicios.auth_service import hash_password
from view.components.toolbar import Toolbar


class UsersFrame(ttk.Frame):
    def __init__(self, parent: tk.Widget, frame_manager: FrameManager) -> None:
        super().__init__(parent)
        self.frame_manager = frame_manager
        self.service = UserService()
        self.current_user: User | None = None

        # Toolbar
        toolbar = Toolbar(self, on_back=self._go_back)
        toolbar.pack(fill=tk.X)

        # Main container
        main = ttk.Frame(self, padding=10)
        main.pack(fill=tk.BOTH, expand=True, padx=8, pady=8)
        main.columnconfigure(0, weight=1)
        main.rowconfigure(1, weight=1)

        # Formulario de alta
        self.form_create = ttk.LabelFrame(main, text="Nuevo Usuario")
        self.form_create.grid(column=0, row=0, sticky="ew", padx=5, pady=5)
        for i in range(4):
            self.form_create.columnconfigure(i, weight=1)

        ttk.Label(self.form_create, text="Username:").grid(column=0, row=0, sticky="e", padx=4, pady=4)
        self.username_var = tk.StringVar()
        ttk.Entry(self.form_create, textvariable=self.username_var).grid(column=1, row=0, sticky="ew", padx=4, pady=4)

        ttk.Label(self.form_create, text="Nombre completo:").grid(column=2, row=0, sticky="e", padx=4, pady=4)
        self.fullname_var = tk.StringVar()
        ttk.Entry(self.form_create, textvariable=self.fullname_var).grid(column=3, row=0, sticky="ew", padx=4, pady=4)

        ttk.Label(self.form_create, text="Password:").grid(column=0, row=1, sticky="e", padx=4, pady=4)
        self.password_var = tk.StringVar()
        ttk.Entry(self.form_create, textvariable=self.password_var, show="*").grid(column=1, row=1, sticky="ew", padx=4, pady=4)

        ttk.Label(self.form_create, text="Email:").grid(column=2, row=1, sticky="e", padx=4, pady=4)
        self.email_var = tk.StringVar()
        ttk.Entry(self.form_create, textvariable=self.email_var).grid(column=3, row=1, sticky="ew", padx=4, pady=4)

        ttk.Label(self.form_create, text="Rol:").grid(column=0, row=2, sticky="e", padx=4, pady=4)
        self.role_var = tk.StringVar(value="user")
        self.role_cb = ttk.Combobox(self.form_create, textvariable=self.role_var, values=["user", "admin"], state="readonly")
        self.role_cb.grid(column=1, row=2, sticky="ew", padx=4, pady=4)

        self.btn_crear = ttk.Button(self.form_create, text="Crear", command=self._crear_usuario)
        self.btn_crear.grid(column=2, row=2, columnspan=2, sticky="ew", padx=4, pady=4)

        # Listado
        list_frame = ttk.LabelFrame(main, text="Usuarios")
        list_frame.grid(column=0, row=1, sticky="nsew", padx=5, pady=5)
        list_frame.columnconfigure(0, weight=1)
        list_frame.rowconfigure(0, weight=1)

        cols = ("id", "username", "full_name", "email", "role", "is_active", "created_at")
        self.tree = ttk.Treeview(list_frame, columns=cols, show="headings", selectmode="browse")
        for c in cols:
            self.tree.heading(c, text=c)
            self.tree.column(c, width=120, anchor="center")
            try:
                self.tree.column(c, stretch=True)
            except Exception:
                pass
        self.tree.column("username", width=140, anchor="w")
        self.tree.column("full_name", width=180, anchor="w")
        self.tree.column("email", width=200, anchor="w")
        self.tree.column("created_at", width=180, anchor="center")

        vsb = ttk.Scrollbar(list_frame, orient="vertical", command=self.tree.yview)
        hsb = ttk.Scrollbar(list_frame, orient="horizontal", command=self.tree.xview)
        self.tree.configure(yscrollcommand=vsb.set, xscrollcommand=hsb.set)
        self.tree.grid(column=0, row=0, sticky="nsew")
        vsb.grid(column=1, row=0, sticky="ns")
        hsb.grid(column=0, row=1, sticky="ew")
        # Zebra rows
        try:
            self.tree.tag_configure("odd", background="#f7f7f7")
            self.tree.tag_configure("even", background="#ffffff")
        except Exception:
            pass

        # Formulario de edición
        edit = ttk.LabelFrame(main, text="Editar Usuario")
        edit.grid(column=0, row=2, sticky="ew", padx=5, pady=5)
        for i in range(6):
            edit.columnconfigure(i, weight=1)

        self.edit_id_var = tk.StringVar()
        self.edit_username_var = tk.StringVar()
        self.edit_fullname_var = tk.StringVar()
        self.edit_email_var = tk.StringVar()
        self.edit_role_var = tk.StringVar(value="user")
        self.edit_active_var = tk.BooleanVar(value=True)
        self.edit_password_var = tk.StringVar()

        ttk.Label(edit, text="ID:").grid(column=0, row=0, sticky="e", padx=4, pady=4)
        ttk.Label(edit, textvariable=self.edit_id_var).grid(column=1, row=0, sticky="w", padx=4, pady=4)

        ttk.Label(edit, text="Username:").grid(column=2, row=0, sticky="e", padx=4, pady=4)
        ttk.Entry(edit, textvariable=self.edit_username_var).grid(column=3, row=0, sticky="ew", padx=4, pady=4)

        ttk.Label(edit, text="Nombre completo:").grid(column=4, row=0, sticky="e", padx=4, pady=4)
        ttk.Entry(edit, textvariable=self.edit_fullname_var).grid(column=5, row=0, sticky="ew", padx=4, pady=4)

        ttk.Label(edit, text="Email:").grid(column=0, row=1, sticky="e", padx=4, pady=4)
        ttk.Entry(edit, textvariable=self.edit_email_var).grid(column=1, row=1, sticky="ew", padx=4, pady=4)

        ttk.Label(edit, text="Rol:").grid(column=2, row=1, sticky="e", padx=4, pady=4)
        self.edit_role_cb = ttk.Combobox(edit, textvariable=self.edit_role_var, values=["user", "admin"], state="readonly")
        self.edit_role_cb.grid(column=3, row=1, sticky="ew", padx=4, pady=4)

        self.edit_active_cb = ttk.Checkbutton(edit, text="Activo", variable=self.edit_active_var)
        self.edit_active_cb.grid(column=4, row=1, sticky="w", padx=4, pady=4)

        ttk.Label(edit, text="Nueva contraseña:").grid(column=0, row=2, sticky="e", padx=4, pady=4)
        ttk.Entry(edit, textvariable=self.edit_password_var, show="*").grid(column=1, row=2, sticky="ew", padx=4, pady=4)

        btns = ttk.Frame(edit)
        btns.grid(column=4, row=2, columnspan=2, sticky="e", padx=4, pady=4)
        self.btn_eliminar = ttk.Button(btns, text="Eliminar", command=self._eliminar_usuario)
        self.btn_eliminar.pack(side=tk.RIGHT, padx=4)
        ttk.Button(btns, text="Guardar cambios", command=self._guardar_cambios).pack(side=tk.RIGHT, padx=4)
        ttk.Button(btns, text="Limpiar selección", command=self._limpiar_edicion).pack(side=tk.RIGHT, padx=4)

        # Eventos
        self.tree.bind("<<TreeviewSelect>>", self._on_tree_select)

    def on_show(self, current_user: User | None = None) -> None:
        if current_user is not None:
            self.current_user = current_user
        self._refresh_list()
        self._apply_permissions()
        # Para no admin, auto seleccionar su propio registro para editar
        if self.current_user and self.current_user.role != "admin":
            items = self.tree.get_children()
            if items:
                self.tree.selection_set(items[0])
                self.tree.focus(items[0])
                self._on_tree_select(None)

    def _go_back(self) -> None:
        self.frame_manager.pop()

    def _refresh_list(self) -> None:
        for i in self.tree.get_children():
            self.tree.delete(i)
        users = self.service.list_users()
        if self.current_user and self.current_user.role != "admin":
            users = [u for u in users if u.id == self.current_user.id]
        for idx, u in enumerate(users):
            self.tree.insert(
                "",
                tk.END,
                values=(
                    u.id,
                    u.username,
                    (u.full_name or ""),
                    (u.email or ""),
                    u.role,
                    int(u.is_active),
                    u.created_at,
                ),
                tags=("odd" if idx % 2 else "even",),
            )

    def _on_tree_select(self, event: object) -> None:
        sel = self.tree.selection()
        if not sel:
            return
        values = self.tree.item(sel[0], "values")
        # values: id, username, full_name, email, role, is_active, created_at
        self.edit_id_var.set(str(values[0]))
        self.edit_username_var.set(values[1])
        self.edit_fullname_var.set(values[2])
        self.edit_email_var.set(values[3])
        self.edit_role_var.set(values[4])
        self.edit_active_var.set(bool(int(values[5])))
        self.edit_password_var.set("")
        if self.current_user and self.current_user.role != "admin" and int(values[0]) != int(self.current_user.id or -1):
            messagebox.showerror("Permiso denegado", "Solo puedes editar tu propio usuario.")
            self.tree.selection_remove(sel[0])
            self._limpiar_edicion()

    def _limpiar_edicion(self) -> None:
        self.edit_id_var.set("")
        self.edit_username_var.set("")
        self.edit_fullname_var.set("")
        self.edit_email_var.set("")
        self.edit_role_var.set("user")
        self.edit_active_var.set(True)
        self.edit_password_var.set("")

    def _crear_usuario(self) -> None:
        username = self.username_var.get().strip()
        full_name = self.fullname_var.get().strip() or None
        email = self.email_var.get().strip() or None
        role = (self.role_var.get() or "user").strip()
        password = self.password_var.get()
        if not username or not password:
            messagebox.showerror("Error", "Username y password son obligatorios")
            return
        try:
            pwd_hash = hash_password(password)
            self.service.create_user(
                username=username,
                password_hash=pwd_hash,
                full_name=full_name,
                email=email,
                role=role,
            )
            self._refresh_list()
            self.password_var.set("")
            # Conservar username si desea crear varios
        except Exception as exc:
            messagebox.showerror("Error", f"No se pudo crear usuario: {exc}")

    def _guardar_cambios(self) -> None:
        user_id_str = self.edit_id_var.get().strip()
        if not user_id_str:
            messagebox.showerror("Error", "Seleccione un usuario del listado")
            return
        try:
            user_id = int(user_id_str)
        except ValueError:
            messagebox.showerror("Error", "ID de usuario inválido")
            return

        username = self.edit_username_var.get().strip()
        if not username:
            messagebox.showerror("Error", "El username es obligatorio")
            return
        full_name = self.edit_fullname_var.get().strip() or None
        email = self.edit_email_var.get().strip() or None
        role = (self.edit_role_var.get() or "user").strip()
        is_active = bool(self.edit_active_var.get())

        # Password opcional
        pwd = self.edit_password_var.get()
        pwd_hash = None
        if pwd:
            from servicios.auth_service import hash_password

            pwd_hash = hash_password(pwd)

        try:
            if self.current_user and self.current_user.role != "admin" and user_id != int(self.current_user.id or -1):
                messagebox.showerror("Permiso denegado", "Solo puedes editar tu propio usuario.")
                return
            # Si no es admin, no permitir cambiar rol ni activo
            if self.current_user and self.current_user.role != "admin":
                role = None  # no enviar cambio de rol
                # mantener el estado actual (no enviar flag de cambio)
                is_active = None  # type: ignore[assignment]

            self.service.update_user(
                user_id,
                username=username,
                full_name=full_name,
                email=email,
                role=role,  # type: ignore[arg-type]
                is_active=is_active,  # type: ignore[arg-type]
                password_hash=pwd_hash,
            )
            self._refresh_list()
            self._limpiar_edicion()
        except Exception as exc:
            messagebox.showerror("Error", f"No se pudo actualizar: {exc}")

    def _eliminar_usuario(self) -> None:
        # Solo admin puede eliminar
        if not (self.current_user and self.current_user.role == "admin"):
            messagebox.showerror("Permiso denegado", "Solo un administrador puede eliminar usuarios.")
            return
        user_id_str = self.edit_id_var.get().strip()
        if not user_id_str:
            messagebox.showerror("Error", "Seleccione un usuario del listado")
            return
        try:
            user_id = int(user_id_str)
        except ValueError:
            messagebox.showerror("Error", "ID de usuario inválido")
            return
        # Evitar que un admin se elimine a sí mismo para no bloquear el acceso
        if self.current_user and int(self.current_user.id or -1) == user_id:
            messagebox.showerror("Acción no permitida", "No puedes eliminar tu propio usuario mientras estás conectado.")
            return
        # Confirmación
        if not messagebox.askyesno("Confirmar", "¿Eliminar el usuario seleccionado? Esta acción no se puede deshacer."):
            return
        try:
            ok = self.service.delete_user(user_id)
            if ok:
                self._refresh_list()
                self._limpiar_edicion()
            else:
                messagebox.showerror("Error", "No se pudo eliminar el usuario (no encontrado).")
        except Exception as exc:
            messagebox.showerror("Error", f"No se pudo eliminar: {exc}")

    def _apply_permissions(self) -> None:
        # Deshabilitar creación y restricciones de edición para no-admin
        is_admin = bool(self.current_user and self.current_user.role == "admin")
        self._set_children_state(self.form_create, enabled=is_admin)
        # En edición, bloquear rol y activo si no admin
        try:
            if is_admin:
                self.edit_role_cb.state(["!disabled"])  # enable
                self.edit_active_cb.state(["!disabled"])  # enable
                self.btn_eliminar.state(["!disabled"])  # enable
            else:
                self.edit_role_cb.state(["disabled"])  # disable
                self.edit_active_cb.state(["disabled"])  # disable
                self.btn_eliminar.state(["disabled"])  # disable
        except Exception:
            pass

    @staticmethod
    def _set_children_state(frame: ttk.Frame, *, enabled: bool) -> None:
        state_flag = "!disabled" if enabled else "disabled"
        for child in frame.winfo_children():
            try:
                child.state([state_flag])  # type: ignore[attr-defined]
            except Exception:
                try:
                    child.configure(state=("normal" if enabled else "disabled"))
                except Exception:
                    pass
