"""Gestor de Frames con navegación tipo stack.

Todos los frames se mantienen vivos (no se destruyen), se ocultan y muestran
usando `pack_forget()` y `pack(fill='both', expand=True)` para preservar estado.
"""
from __future__ import annotations

from typing import Any, Dict, List, Optional, Type
import tkinter as tk


class FrameManager:
    """Maneja navegación entre `tk.Frame` mediante una pila (stack)."""

    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self._registry: Dict[str, Type[tk.Frame]] = {}
        self._instances: Dict[str, tk.Frame] = {}
        self._stack: List[str] = []

    def register(self, name: str, frame_cls: Type[tk.Frame]) -> None:
        """Registra la clase de frame asociada a un nombre."""
        self._registry[name] = frame_cls

    def _get_or_create(self, name: str, **kwargs: Any) -> tk.Frame:
        if name in self._instances:
            return self._instances[name]
        if name not in self._registry:
            raise KeyError(f"Frame no registrado: {name}")
        frame_cls = self._registry[name]
        frame = frame_cls(self.root, self)  # type: ignore[call-arg]
        self._instances[name] = frame
        return frame

    def _hide_current(self) -> Optional[tk.Frame]:
        if not self._stack:
            return None
        current_name = self._stack[-1]
        current = self._instances[current_name]
        current.pack_forget()
        return current

    def push(self, name: str, **kwargs: Any) -> tk.Frame:
        """Oculta el actual, muestra (o crea) el nuevo y apila."""
        # Si ya está en el tope, solo refrescar on_show
        if self._stack and self._stack[-1] == name:
            frame = self._instances[name]
            if hasattr(frame, "on_show"):
                getattr(frame, "on_show")(**kwargs)
            return frame

        self._hide_current()
        frame = self._get_or_create(name, **kwargs)
        # Notificar al frame mostrado
        if hasattr(frame, "on_show"):
            getattr(frame, "on_show")(**kwargs)
        frame.pack(fill="both", expand=True)
        self._stack.append(name)
        return frame

    def pop(self) -> bool:
        """Oculta el actual y muestra el anterior. Devuelve True si navegó."""
        if len(self._stack) <= 1:
            return False
        current_name = self._stack.pop()
        current = self._instances[current_name]
        current.pack_forget()
        previous_name = self._stack[-1]
        previous = self._instances[previous_name]
        previous.pack(fill="both", expand=True)
        if hasattr(previous, "on_show"):
            getattr(previous, "on_show")()
        return True

    def show(self, name: str, **kwargs: Any) -> tk.Frame:
        """Muestra un frame registrado, ocultando el actual. Lo apila también."""
        return self.push(name, **kwargs)

    @property
    def size(self) -> int:
        return len(self._stack)

    @property
    def can_pop(self) -> bool:
        return len(self._stack) > 1

    def current(self) -> Optional[tk.Frame]:
        if not self._stack:
            return None
        return self._instances[self._stack[-1]]

