"""Vista de eventos del patrón Observer; consulta periódica con after()."""

from __future__ import annotations

import tkinter as tk
from tkinter import ttk

from ...app.controlador import Controlador


class VistaEventos(ttk.Frame):
    """Consume eventos del controlador desde el hilo de Tkinter."""

    def __init__(self, padre: ttk.Notebook, controlador: Controlador) -> None:
        super().__init__(padre, padding=12)
        self.controlador = controlador
        self._after_id: str | None = None
        self.texto_eventos = tk.Text(
            self,
            font=("Consolas", 11),
            relief="flat",
            padx=16,
            pady=16,
            background="#ffffff",
            foreground="#1f2937",
            state="disabled",
        )
        self.texto_eventos.pack(fill="both", expand=True)

    def iniciar_escucha(self) -> None:
        """Comienza a consultar la cola cada 500 ms, sin bloquear Tkinter."""
        if self._after_id is None:
            self._consultar_eventos()

    def _consultar_eventos(self) -> None:
        """Añade eventos nuevos y programa la siguiente consulta."""
        self._after_id = None
        try:
            pendientes = self.controlador.pendientes()
            if pendientes:
                self.texto_eventos.configure(state="normal")
                for evento in pendientes:
                    self.texto_eventos.insert("end", evento + "\n")
                self.texto_eventos.see("end")
                self.texto_eventos.configure(state="disabled")
        except Exception as exc:
            self.texto_eventos.configure(state="normal")
            self.texto_eventos.insert("end", f"Error al leer eventos: {exc}\n")
            self.texto_eventos.configure(state="disabled")

        if self.winfo_exists():
            self._after_id = self.after(500, self._consultar_eventos)

    def detener_escucha(self) -> None:
        """Cancela la consulta pendiente cuando se cierra la ventana."""
        if self._after_id is not None:
            self.after_cancel(self._after_id)
            self._after_id = None