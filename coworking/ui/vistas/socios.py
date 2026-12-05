"""Formulario de alta y tabla de socios."""

from __future__ import annotations

import tkinter as tk
from collections.abc import Callable, Mapping, Sequence
from tkinter import messagebox, ttk

from ...app.controlador import Controlador
from ..componentes.tabla import TablaRegistros

class VistaSocios(ttk.Frame):
    """Registra socios mediante Controlador.alta_socio y los presenta."""

    COLUMNAS = ("clave", "nombre", "correo", "nivel")

    def __init__(
            self,
            padre: ttk.Notebook,
            controlador: Controlador,
            al_actualizar: Callable[[Controlador], None],
    ) -> None:
        super().__init__(padre, padding=12)
        self.controlador = controlador
        self.al_actualizar = al_actualizar
        self.nombre_socio = tk.StringVar()
        self.correo_socio = tk.StringVar()
        self.nivel_socio = tk.StringVar(value="BASICO")

        self._crear_formulario()
        self.tabla = TablaRegistros(self, self.COLUMNAS)
        self.tabla.pack(fill=tk.BOTH, expand=True)

    def _crear_formulario(self) -> None:
        """Construye los campos de nombre, correo y nivel de membresía."""
        formulario = ttk.LabelFrame(
            self, text="Registrar un nuevo socio", padding=(14,12)
        )
        formulario.pack(fill="x", pady=(0,14))

        for columna, etiqueta in enumerate(
                ("Nombre", "Correo electrónico", "Nivel")
        ):
            ttk.Label(formulario, text=etiqueta).grid( row=0, column=columna, sticky="w", padx=(0,12), pady=(0,5))

        self.entrada_nombre_socio = ttk.Entry(formulario, textvariable=self.nombre_socio, width=25)

        self.entrada_nombre_socio.grid(
            row=1,column=0, sticky="ew", padx=(0,12),
        )

        ttk.Entry(formulario, textvariable=self.correo_socio, width=30).grid(
            row=1,column=1, sticky="ew", padx=(0,12),
        )

        ttk.Combobox(
            formulario,
            textvariable=self.nivel_socio,
            values=("BASICO", "PLATA", "ORO"),
            state="readonly",
            width=12,
        ).grid(
            row=1,column=2, sticky="ew", padx=(0,12)
        )

        ttk.Button(
            formulario,
            text="Guardar socio",
            style="primary.TButton",
            command=self.guardar_socio
        ).grid(row=1, column=3, sticky="ew")

        ttk.Label(
            formulario,
            textvariable="El controlador crea el socio; el modelo valida nombre, correo y nivel",
            foreground="#536477").grid(row=2, column=0, columnspan=4, sticky="w", padx=(9,0))

    def guardar_socio(self) -> None:
        """Lee los campos y delega el alta en Controlador.alta_socio."""
        nombre = self.entrada_nombre_socio.get().strip()
        correo = self.entrada_nombre_socio.get().strip()
        nivel = self.nivel_socio.get()

        if not nombre or not correo:
            messagebox.showerror(
                "Error de validación",
                "Nombre y correo son obligatorios",
                parent=self.winfo_toplevel()
            )

            return
        try:
            clave = self.controlador.alta_socio(nombre, correo, nivel)
        except Exception as e:
            messagebox.showerror(messagebox.showerror("No se pudo registrar", str(e), parent=self.winfo_toplevel()))
            return

        self.al_actualizar()
        self.tabla.seleccionar_clave(clave)
        self.nombre_socio.set("")
        self.correo_socio.set("")
        self.entrada_nombre_socio.focus_set()
        messagebox.showinfo(
            "Socio registrado",
            f"Se registro correctamente el socio con clave: {clave}",
            parent=self.winfo.toplevel()
        )

    def actualizar(self, filas: Sequence[Mapping[str, str]]) -> None:
        """
        Actualiza los registros mostrados en la tabla.

        Args:
            filas: Socios preparados por el controlador.
        """
        self.tabla.actualizar(filas)
