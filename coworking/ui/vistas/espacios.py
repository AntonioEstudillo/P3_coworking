"""Formulario de alta y tabla de espacios de coworking."""

from __future__ import annotations

import tkinter as tk
from collections.abc import Callable, Mapping, Sequence
from tkinter import messagebox, ttk

from ...app.controlador import Controlador, TIPOS
from ..componentes.tabla import TablaRegistros

class VistaEspacios(ttk.Frame):
    """Registra espacios mediante Controlador.alta_espacio y los presenta."""

    COLUMNAS = ("clave", "tipo" , "nombre", "precio", "atributo")

    def __init__(
            self,
            parent: ttk.Notebook,
            controlador: Controlador,
            al_actualizar: Callable[[Controlador], None],
    ) -> None:
        super().__init__(padre, padding=12)
        self.controlador = controlador
        self.al_actualizar = al_actualizar

        self.tipo_espacio = tk.StringVar(value="ESC")
        self.nombre_espacio = tk.StringVar()
        self.precio_espacio = tk.StringVar()
        self.valor_espacio = tk.StringVar()
        self.descripcion_tipo = tk.StringVar()
        self.etiqueta_atributo = tk.StringVar()

        self._crear_formulario()
        self.tabla = TablaRegistros(self, self.COLUMNAS)
        self.tabla.pack(fill="both", expand=True)

    def _crear_formulario(self) -> None:
        """Construye las entradas; la validación de dominio queda en el modelo."""

        formulario = ttk.LabelFrame(self, text="Registrar nuevo espacio", padding=(14,12))

        formulario.pack(fill="x", pady=(0,14))

        for columna, etiqueta in enumerate(("tipo", "nombre", "Precio base($)")):
            ttk.Label(formulario, text=etiqueta).grid(row=0, column=columna, sticky="w", padx=(0,12), pady=(0,14))

        ttk.Label(formulario, textvariable=self.etiqueta_atributo).grid(
            row=0, column=3, sticky="w", padx=(0, 12), pady=(0, 5)
        )

        self.selector_tipo_espacio = ttk.Combobox(
            formulario,
            textvariable=self.tipo_espacio,
            values=tuple(TIPOS),
            state="readonly",
            width=9,
        )
        self.selector_tipo_espacio.grid(
            row=1, column=0, sticky="ew", padx=(0, 12)
        )
        self.selector_tipo_espacio.bind(
            "<<ComboboxSelected>>", self._cambiar_tipo_espacio
        )
        self.entrada_nombre_espacio = ttk.Entry(
            formulario, textvariable=self.nombre_espacio, width=24
        )
        self.entrada_nombre_espacio.grid(
            row=1, column=1, sticky="ew", padx=(0, 12)
        )
        ttk.Entry(
            formulario, textvariable=self.precio_espacio, width=15
        ).grid(row=1, column=2, sticky="ew", padx=(0, 12))
        ttk.Entry(
            formulario, textvariable=self.valor_espacio, width=16
        ).grid(row=1, column=3, sticky="ew", padx=(0, 12))
        ttk.Button(
            formulario,
            text="Guardar espacio",
            style="Primario.TButton",
            command=self.guardar_espacio,
        ).grid(row=1, column=4, sticky="ew")
        ttk.Label(
            formulario,
            textvariable=self.descripcion_tipo,
            foreground="#536477",
        ).grid(row=2, column=0, columnspan=4, sticky="w", pady=(9, 0))
        for columna in range(4):
            formulario.columnconfigure(columna, weight=1)
        self._cambiar_tipo_espacio()

    def _cambiar_tipo_espacio(self, _evento: object = None) -> None:
        """Actualiza la ayuda del atributo al cambiar el tipo de espacio."""
        ayudas = {
            "ESC": ("Monitores", "Escritorio · 0 a 3 monitores"),
            "SAL": ("Capacidad", "Sala de juntas · 4 a 30 personas"),
            "CAB": ("Aislamiento (dB)", "Cabina · aislamiento entre 20 y 60 dB"),
        }
        etiqueta, descripcion = ayudas.get(self.tipo_espacio.get(), ("Atributo", ""))
        self.etiqueta_atributo.set(etiqueta)
        self.descripcion_tipo.set(descripcion)

    def guardar_espacio(self) -> None:
        """Convierte entradas y delega el registro al controlador."""
        tipo = self.tipo_espacio.get()
        nombre = self.nombre_espacio.get().strip()
        texto_precio = self.precio_espacio.get().strip()
        texto_valor = self.valor_espacio.get().strip()

        if not nombre or not texto_precio or not texto_valor:
            messagebox.showwarning(
                "Faltan datos", "Completa nombre, precio y atributo.",
                parent=self.winfo_toplevel(),
            )
            return

        try:
            precio = float(texto_precio.replace(",", "."))
            valor = int(texto_valor)
        except ValueError:
            messagebox.showwarning(
                "Formato incorrecto",
                "El precio debe ser numérico (ejemplo: 150.00) "
                "y el atributo un número entero.",
                parent=self.winfo_toplevel(),
            )
            return

        try:
            clave = self.controlador.alta_espacio(tipo, nombre, precio, valor)
        except Exception as exc:
            messagebox.showerror(
                "No se pudo registrar", str(exc), parent=self.winfo_toplevel()
            )
            return

        self.al_actualizar()
        self.tabla.seleccionar_clave(clave)
        self.nombre_espacio.set("")
        self.precio_espacio.set("")
        self.valor_espacio.set("")
        self.entrada_nombre_espacio.focus_set()
        messagebox.showinfo(
            "Espacio registrado",
            f"Se registró correctamente el espacio {clave}.",
            parent=self.winfo_toplevel(),
        )

    def al_actualizar(self, filas: Sequence[Mapping[str, str]]) -> None:
        """Actualiza la tabla con las filas preparadas por el controlador."""
        self.tabla.actualizar(filas)