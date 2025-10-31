"""Toolbar simple con botón Volver."""
from __future__ import annotations

import tkinter as tk
from tkinter import ttk
from typing import Callable


class Toolbar(ttk.Frame):
    def __init__(self, parent: tk.Widget, on_back: Callable[[], None]) -> None:
        super().__init__(parent)
        self.on_back = on_back
        btn_back = ttk.Button(self, text="Volver", command=self.on_back)
        btn_back.pack(side=tk.LEFT, padx=8, pady=6)
        sep = ttk.Separator(self, orient="horizontal")
        sep.pack(side=tk.BOTTOM, fill=tk.X)
