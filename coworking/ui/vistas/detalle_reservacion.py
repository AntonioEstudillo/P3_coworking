"""Diálogo de solo lectura con las líneas y totales de una reservación."""

from __future__ import annotations

import tkinter as tk
from collections.abc import Mapping
from tkinter import ttk

from ..componentes.tabla import TablaRegistros


class DialogoDetalleReservacion(tk.Toplevel):
    """Muestra el detalle preparado por Controlador, sin acceder al modelo."""

    COLUMNAS = ("clave", "nombre", "tipo", "dias", "importe")

    def __init__(self, padre: tk.Misc, datos: Mapping[str, object]) -> None:
        """Inicializa la ventana secundaria y sus componentes.

        Args:
            padre: Ventana principal de Tkinter.
            datos: Diccionario generado por Controlador.detalle_reservacion().
        """
        super().__init__(padre)
        self.title(f"Detalle de reservación | {datos['clave']}")
        self.geometry("790x420")
        self.minsize(620, 360)
        self.transient(padre)
        self._crear_componentes(datos)
        self.focus_set()

    def _crear_componentes(self, datos: Mapping[str, object]) -> None:
        """Crea los datos generales, tabla de líneas y resumen monetario.

        Args:
            datos: Datos de presentación entregados por el controlador.
        """
        contenedor = ttk.Frame(self, padding=18)
        contenedor.pack(fill="both", expand=True)

        ttk.Label(
            contenedor,
            text=f"Reservación {datos['clave']}",
            font=("Segoe UI", 16, "bold"),
        ).pack(anchor="w", pady=(0, 6))

        ttk.Label(
            contenedor,
            text=(
                f"Socio: {datos['socio']}    ·    "
                f"Fecha: {datos['fecha']}    ·    "
                f"Estado: {datos['estado']}"
            ),
        ).pack(anchor="w", pady=(0, 12))

        ttk.Label(
            contenedor, text="Espacios y días", font=("Segoe UI", 11, "bold")
        ).pack(anchor="w", pady=(0, 6))

        self.tabla = TablaRegistros(contenedor, self.COLUMNAS)
        self.tabla.pack(fill="both", expand=True)
        lineas = datos["lineas"]
        self.tabla.actualizar(lineas)

        resumen = ttk.Frame(contenedor)
        resumen.pack(fill="x", pady=(12, 0))
        ttk.Label(
            resumen,
            text=(
                f"Subtotal: ${datos['subtotal']}    "
                f"Descuento: ${datos['descuento']}    "
                f"Total: ${datos['total']}"
            ),
            font=("Segoe UI", 11, "bold"),
        ).pack(side="left")
        ttk.Button(
            resumen, text="Cerrar", command=self.destroy,
        ).pack(side="right")