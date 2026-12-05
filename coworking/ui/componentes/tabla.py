"""Componente de tabla reutilizable para las vistas Tkinter."""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from tkinter import ttk

from ..tema import BLANCO, FONDO


class TablaRegistros(ttk.Frame):
    """Muestra registros tabulares y permite seleccionar una fila por clave.

    Es un widget de presentación: recibe diccionarios preparados por el
    controlador. No conoce entidades del modelo ni ejecuta consultas SQL.
    """

    def __init__(
        self,
        padre: ttk.Frame,
        columnas: tuple[str, ...],
    ) -> None:
        super().__init__(padre)
        self.columnas = columnas

        self.tabla = ttk.Treeview(
            self, columns=columnas, show="headings", selectmode="browse"
        )
        # Dos tonos suaves para distinguir visualmente las filas.
        self.tabla.tag_configure("par", background=BLANCO)
        self.tabla.tag_configure("impar", background=FONDO)

        for columna in columnas:
            self.tabla.heading(
                columna, text=columna.replace("_", " ").capitalize()
            )
            self.tabla.column(columna, width=145, anchor="w", stretch=True)

        barra = ttk.Scrollbar(self, orient="vertical", command=self.tabla.yview)
        self.tabla.configure(yscrollcommand=barra.set)
        barra.pack(side="right", fill="y")
        self.tabla.pack(side="left", fill="both", expand=True)

    def actualizar(self, filas: Sequence[Mapping[str, str]]) -> None:
        """Sustituye las filas mostradas por los datos recibidos."""
        existentes = self.tabla.get_children()
        if existentes:
            self.tabla.delete(*existentes)
        for indice, fila in enumerate(filas):
            etiqueta = "par" if indice % 2 == 0 else "impar"
            self.tabla.insert(
                "", "end",
                values=[fila[columna] for columna in self.columnas],
                tags=(etiqueta,),
            )

    def seleccionar_clave(self, clave: str) -> bool:
        """Selecciona la primera fila con esa clave; indica si la encontró."""
        for identificador in self.tabla.get_children():
            if self.tabla.set(identificador, "clave") == clave:
                self.tabla.selection_set(identificador)
                self.tabla.focus(identificador)
                self.tabla.see(identificador)
                return True
        return False
