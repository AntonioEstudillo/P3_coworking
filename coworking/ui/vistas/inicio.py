"""Vista de resumen y revisión manual del monitor."""

from __future__ import annotations

import tkinter as tk
from collections.abc import Callable
from tkinter import messagebox, ttk

from ...app.controlador import Controlador

class VistaInicio(ttk.Frame):
    """Presenta los contadores generales y permite revisar reservaciones."""
    def __init__(
        self,
        padre: ttk.Notebook,
        controlador: Controlador,
        al_actualizar: Callable[[Controlador], None],
    )->None:
        super().__init__(padre,padding=18)
        self.controlador = controlador
        self.al_actualizar = al_actualizar
        self.resumen = tk.StringVar(value="Cargando datos")

        ttk.Label(
            self, text="Estado general", font=("Segoe UI", 15, "bold")
        ).pack(anchor="w")
        ttk.Label(
            self, textvariable=self.resumen, font=("Segoe UI", 13)
        ).pack(anchor="w", pady=18)

        ttk.Button(
            self, text="Revisar reservaciones ahora", command=self.revisar
        ).pack(anchor="w", pady=24)

    def actualizar(
            self,
            espacios: int,
            socios: int,
            reservaciones: int
    ) -> None:
        """
        Actualiza los contadores del resumen general.

        Args:
            espacios (int): Número de espacios registrados.
            socios (int): Número de socios registrados.
            reservaciones (int): Número de reservaciones
                almacenadas en el sistema.

        Returns:
            None: No devuelve ningún valor.
        """
        self.resumen.set(
            f"{espacios} espacios   ·   "
            f"{socios} socios   ·   "
            f"{reservaciones} reservaciones"
        )

    def revisar(self) -> None:
        """Pide al controlador una revisión; muestra resultados o errores."""

        try:
            canceladas, alertas = self.controlador.revisar()
            self.al_actualizar(),
            messagebox.showinfo(
                "Revision terminada",
                f"Canceladas: {canceladas}\nAlertas nuevas: {alertas}",
                parent=self.winfo_toplevel(),
            )
        except Exception as exc:
            messagebox.showerror(
                "Error de revisión", str(exc), parent=self.winfo_toplevel()
            )




