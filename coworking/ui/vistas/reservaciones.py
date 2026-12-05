"""Vista de reservaciones: apertura, líneas, transiciones y consulta.

La vista solo usa la API pública de Controlador. No importa el modelo
ni el repositorio, y delega las reglas del negocio en el servicio.
"""

from __future__ import annotations

import tkinter as tk
from collections.abc import Callable, Mapping, Sequence
from tkinter import messagebox, ttk
from typing import cast

from ...app.controlador import Controlador
from ..componentes.tabla import TablaRegistros
from .detalle_reservacion import DialogoDetalleReservacion


class VistaReservaciones(ttk.Frame):
    """Administra reservaciones mediante Controlador y muestra su tabla."""

    COLUMNAS = ("clave", "socio", "fecha", "estado", "lineas", "total")

    def __init__(
        self,
        padre: ttk.Notebook,
        controlador: Controlador,
        al_actualizar: Callable[[], None],
    ) -> None:
        """Crea el formulario, guarda el controlador y prepara la tabla."""
        super().__init__(padre, padding=12)
        self.controlador = controlador
        self.al_actualizar = al_actualizar

        # Los combos muestran descripciones, pero conservamos las claves reales.
        self._socios_por_opcion: dict[str, str] = {}
        self._espacios_por_opcion: dict[str, str] = {}
        self._reservaciones_por_opcion: dict[str, str] = {}

        self.socio_elegido = tk.StringVar()
        self.reservacion_elegida = tk.StringVar()
        self.espacio_elegido = tk.StringVar()
        self.dias = tk.StringVar(value="1")
        self.estado_nuevo = tk.StringVar()
        self.mensaje_acciones = tk.StringVar(
            value="Selecciona una reservación para habilitar operaciones."
        )

        self._crear_formularios()
        self.tabla = TablaRegistros(self, self.COLUMNAS)
        self.tabla.pack(fill="both", expand=True)
        self.tabla.tabla.bind(
            "<<TreeviewSelect>>", self._sincronizar_seleccion_de_tabla
        )
        # Atajo: abrir el detalle al hacer doble clic en una reservación.
        self.tabla.tabla.bind("<Double-1>", self.ver_detalle)
        self._actualizar_controles()

    def _crear_formularios(self) -> None:
        """Construye los formularios compactos para dejar más espacio a la tabla."""
        apertura = ttk.LabelFrame(
            self, text="Abrir una reservación", padding=(10, 7)
        )
        apertura.pack(fill="x", pady=(0, 7))

        ttk.Label(apertura, text="Socio registrado").grid(
            row=0, column=0, sticky="w", padx=(0, 9)
        )
        self.combo_socios = ttk.Combobox(
            apertura, textvariable=self.socio_elegido,
            state="readonly", width=56,
        )
        self.combo_socios.grid(row=0, column=1, sticky="ew", padx=(0, 10))
        ttk.Button(
            apertura, text="Abrir reservación", style="Primario.TButton",
            command=self.abrir_reservacion,
        ).grid(row=0, column=2, sticky="ew")
        apertura.columnconfigure(1, weight=1)

        edicion = ttk.LabelFrame(
            self, text="Modificar una reservación existente", padding=(10, 8)
        )
        edicion.pack(fill="x", pady=(0, 8))

        # Primera fila: elección de reservación y consulta de detalle.
        ttk.Label(edicion, text="Reservación").grid(
            row=0, column=0, sticky="w", padx=(0, 10), pady=(0, 6)
        )
        self.combo_reservaciones = ttk.Combobox(
            edicion, textvariable=self.reservacion_elegida,
            state="readonly", width=45,
        )
        self.combo_reservaciones.grid(
            row=0, column=1, columnspan=3, sticky="ew",
            padx=(0, 10), pady=(0, 6)
        )
        self.combo_reservaciones.bind(
            "<<ComboboxSelected>>", self._sincronizar_seleccion_de_combo
        )
        self.boton_detalle = ttk.Button(
            edicion, text="Ver detalle", style="Primario.TButton",
            command=self.ver_detalle,
        )
        self.boton_detalle.grid(row=0, column=4, sticky="ew", pady=(0, 6))

        # Segunda fila: elección de espacio y cantidad de días.
        ttk.Label(edicion, text="Espacio").grid(
            row=1, column=0, sticky="w", padx=(0, 10), pady=(0, 6)
        )
        self.combo_espacios = ttk.Combobox(
            edicion, textvariable=self.espacio_elegido,
            state="readonly", width=42,
        )
        self.combo_espacios.grid(
            row=1, column=1, sticky="ew", padx=(0, 10), pady=(0, 6)
        )
        ttk.Label(edicion, text="Días").grid(
            row=1, column=2, sticky="e", padx=(0, 7), pady=(0, 6)
        )
        self.entrada_dias = ttk.Entry(
            edicion, textvariable=self.dias, width=7
        )
        self.entrada_dias.grid(
            row=1, column=3, sticky="ew", padx=(0, 10), pady=(0, 6)
        )
        self.boton_agregar = ttk.Button(
            edicion, text="Agregar espacio", style="Primario.TButton",
            command=self.agregar_linea,
        )
        self.boton_agregar.grid(row=1, column=4, sticky="ew", pady=(0, 6))

        ttk.Separator(edicion, orient="horizontal").grid(
            row=2, column=0, columnspan=5, sticky="ew", pady=(1, 7)
        )

        # Tercera fila: cambio de estado y explicación contextual.
        ttk.Label(edicion, text="Nuevo estado").grid(
            row=3, column=0, sticky="w", padx=(0, 10), pady=(0, 6)
        )
        self.combo_estados = ttk.Combobox(
            edicion, textvariable=self.estado_nuevo,
            values=(), state="disabled", width=18,
        )
        self.combo_estados.grid(
            row=3, column=1, sticky="w", pady=(0, 6)
        )
        self.boton_estado = ttk.Button(
            edicion, text="Cambiar estado", style="Primario.TButton",
            command=self.cambiar_estado,
        )
        self.boton_estado.grid(row=3, column=4, sticky="ew", pady=(0, 6))
        ttk.Label(
            edicion, textvariable=self.mensaje_acciones,
            foreground="#5A696C",
        ).grid(row=4, column=0, columnspan=5, sticky="w")

        edicion.columnconfigure(1, weight=1)
        edicion.columnconfigure(3, weight=0)
        edicion.columnconfigure(4, minsize=140)

    def _actualizar_controles(self) -> None:
        """Configura las acciones de edición según la reservación elegida.

        Consulta al controlador para conocer las transiciones del modelo y
        desactiva los controles cuando no hay selección o no están permitidos.
        La validación definitiva siempre se realiza en el dominio.
        """
        clave = self._reservaciones_por_opcion.get(
            self.reservacion_elegida.get()
        )
        puede_agregar = False
        permitidos: tuple[str, ...] = ()
        indicacion = "Selecciona una reservación para habilitar operaciones."

        if clave:
            try:
                opciones = self.controlador.opciones_reservacion(clave)
                estado = str(opciones["estado"])
                puede_agregar = bool(opciones["puede_agregar"])
                permitidos = cast(tuple[str, ...], opciones["transiciones"])
                if estado in ("CERRADA", "CANCELADA"):
                    indicacion = (
                        f"Reservación {estado}: solo se permite consultar su detalle."
                    )
                elif estado == "ABIERTA" and "EN_CURSO" not in permitidos:
                    indicacion = (
                        "Agrega al menos una línea antes de pasar a EN_CURSO."
                    )
                else:
                    indicacion = f"Estado actual: {estado}. El modelo valida cada cambio."
            except Exception as exc:
                indicacion = f"No se pudieron consultar las acciones: {exc}"

        agregar_habilitado = puede_agregar and bool(self._espacios_por_opcion)
        self.combo_espacios.configure(
            state="readonly" if agregar_habilitado else "disabled"
        )
        self.entrada_dias.configure(
            state="normal" if agregar_habilitado else "disabled"
        )
        self.boton_agregar.configure(
            state="normal" if agregar_habilitado else "disabled"
        )

        self.combo_estados.configure(
            values=permitidos,
            state="readonly" if permitidos else "disabled",
        )
        if self.estado_nuevo.get() not in permitidos:
            self.estado_nuevo.set(permitidos[0] if permitidos else "")
        self.boton_estado.configure(
            state="normal" if permitidos else "disabled"
        )
        self.mensaje_acciones.set(indicacion)

    @staticmethod
    def _restaurar_opcion(
        selector: ttk.Combobox,
        variable: tk.StringVar,
        opciones: Mapping[str, str],
        clave_anterior: str | None,
    ) -> None:
        """Recarga un combo sin perder la selección si su clave aún existe."""
        selector.configure(values=tuple(opciones))
        etiqueta = next(
            (texto for texto, clave in opciones.items() if clave == clave_anterior),
            "",
        )
        variable.set(etiqueta)

    def actualizar(
        self,
        filas: Sequence[Mapping[str, str]],
        socios: Sequence[Mapping[str, str]],
        espacios: Sequence[Mapping[str, str]],
    ) -> None:
        """Actualiza la tabla y las opciones; preserva claves seleccionadas."""
        clave_socio = self._socios_por_opcion.get(self.socio_elegido.get())
        clave_espacio = self._espacios_por_opcion.get(self.espacio_elegido.get())
        clave_reservacion = self._reservaciones_por_opcion.get(
            self.reservacion_elegida.get()
        )

        self.tabla.actualizar(filas)
        self._socios_por_opcion = {
            f"{s['clave']} · {s['nombre']}": s["clave"] for s in socios
        }
        self._espacios_por_opcion = {
            f"{e['clave']} · {e['nombre']} ({e['tipo']})": e["clave"]
            for e in espacios
        }
        self._reservaciones_por_opcion = {
            f"{r['clave']} · {r['estado']} · {r['socio']}": r["clave"]
            for r in filas
        }

        self._restaurar_opcion(
            self.combo_socios, self.socio_elegido,
            self._socios_por_opcion, clave_socio,
        )
        self._restaurar_opcion(
            self.combo_espacios, self.espacio_elegido,
            self._espacios_por_opcion, clave_espacio,
        )
        self._restaurar_opcion(
            self.combo_reservaciones, self.reservacion_elegida,
            self._reservaciones_por_opcion, clave_reservacion,
        )
        if clave_reservacion:
            self.tabla.seleccionar_clave(clave_reservacion)
        self._actualizar_controles()

    def _seleccionar_reservacion(self, clave: str) -> None:
        """Destaca una reservación tanto en la tabla como en el selector."""
        for etiqueta, identificador in self._reservaciones_por_opcion.items():
            if identificador == clave:
                self.reservacion_elegida.set(etiqueta)
                break
        self.tabla.seleccionar_clave(clave)
        self._actualizar_controles()

    def _sincronizar_seleccion_de_tabla(self, _evento: object = None) -> None:
        """Al pulsar una fila, actualiza el selector de reservaciones."""
        filas = self.tabla.tabla.selection()
        if filas:
            clave = self.tabla.tabla.set(filas[0], "clave")
            for etiqueta, identificador in self._reservaciones_por_opcion.items():
                if identificador == clave:
                    self.reservacion_elegida.set(etiqueta)
                    self._actualizar_controles()
                    return

    def _sincronizar_seleccion_de_combo(self, _evento: object = None) -> None:
        """Al elegir una reservación en el combo, destaca su fila."""
        clave = self._reservaciones_por_opcion.get(self.reservacion_elegida.get())
        if clave:
            self.tabla.seleccionar_clave(clave)
        self._actualizar_controles()

    def ver_detalle(self, _evento: object = None) -> None:
        """Muestra las líneas y los importes de la reservación seleccionada.

        Args:
            _evento: Evento opcional de Tkinter (doble clic en la tabla).

        Returns:
            None: Muestra una ventana secundaria con el detalle.
        """
        clave = self._reservaciones_por_opcion.get(
            self.reservacion_elegida.get()
        )
        # También admite abrir el detalle desde la fila seleccionada.
        if not clave:
            seleccion = self.tabla.tabla.selection()
            if seleccion:
                clave = self.tabla.tabla.set(seleccion[0], "clave")

        if not clave:
            messagebox.showwarning(
                "Selecciona una reservación",
                "Selecciona una reservación para consultar sus líneas.",
                parent=self.winfo_toplevel(),
            )
            return

        try:
            datos = self.controlador.detalle_reservacion(clave)
        except Exception as exc:
            messagebox.showerror(
                "No se pudo consultar el detalle", str(exc),
                parent=self.winfo_toplevel(),
            )
            return

        DialogoDetalleReservacion(self.winfo_toplevel(), datos)

    def abrir_reservacion(self) -> None:
        """Abre una reservación con el socio elegido, mediante Controlador."""
        clave_socio = self._socios_por_opcion.get(self.socio_elegido.get())
        if not clave_socio:
            messagebox.showwarning(
                "Falta un socio", "Selecciona un socio para abrir la reservación.",
                parent=self.winfo_toplevel(),
            )
            return
        try:
            clave_reservacion = self.controlador.abrir(clave_socio)
        except Exception as exc:
            messagebox.showerror(
                "No se pudo abrir", str(exc), parent=self.winfo_toplevel()
            )
            return

        self.al_actualizar()
        self._seleccionar_reservacion(clave_reservacion)
        messagebox.showinfo(
            "Reservación abierta", f"Reservación {clave_reservacion} creada.",
            parent=self.winfo_toplevel(),
        )

    def agregar_linea(self) -> None:
        """Agrega días de un espacio a la reservación seleccionada."""
        clave_reservacion = self._reservaciones_por_opcion.get(
            self.reservacion_elegida.get()
        )
        clave_espacio = self._espacios_por_opcion.get(self.espacio_elegido.get())
        if not clave_reservacion or not clave_espacio:
            messagebox.showwarning(
                "Faltan datos", "Selecciona una reservación y un espacio.",
                parent=self.winfo_toplevel(),
            )
            return
        try:
            dias = int(self.dias.get().strip())
        except ValueError:
            messagebox.showwarning(
                "Días inválidos", "Introduce un número entero de días.",
                parent=self.winfo_toplevel(),
            )
            return

        try:
            self.controlador.agregar(clave_reservacion, clave_espacio, dias)
        except Exception as exc:
            messagebox.showerror(
                "No se pudo agregar", str(exc), parent=self.winfo_toplevel()
            )
            return

        self.al_actualizar()
        self._seleccionar_reservacion(clave_reservacion)
        self.dias.set("1")
        messagebox.showinfo(
            "Línea agregada", "El espacio se agregó correctamente a la reservación.",
            parent=self.winfo_toplevel(),
        )

    def cambiar_estado(self) -> None:
        """Solicita una transición de estado; la valida el dominio."""
        clave_reservacion = self._reservaciones_por_opcion.get(
            self.reservacion_elegida.get()
        )
        nuevo_estado = self.estado_nuevo.get()
        if not clave_reservacion:
            messagebox.showwarning(
                "Falta reservación", "Selecciona una reservación para modificar.",
                parent=self.winfo_toplevel(),
            )
            return
        if nuevo_estado in ("CERRADA", "CANCELADA"):
            confirmado = messagebox.askyesno(
                "Confirmar cambio",
                f"¿Cambiar {clave_reservacion} al estado {nuevo_estado}?",
                parent=self.winfo_toplevel(),
            )
            if not confirmado:
                return
        try:
            self.controlador.cambiar(clave_reservacion, nuevo_estado)
        except Exception as exc:
            messagebox.showerror(
                "No se pudo cambiar el estado", str(exc),
                parent=self.winfo_toplevel(),
            )
            return

        self.al_actualizar()
        self._seleccionar_reservacion(clave_reservacion)
        messagebox.showinfo(
            "Estado actualizado",
            f"Reservación {clave_reservacion}: {nuevo_estado}.",
            parent=self.winfo_toplevel(),
        )
