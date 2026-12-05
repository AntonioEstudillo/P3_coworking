"""Vista de reportes visuales de P3_coworking (solo presentación).

Todos los indicadores llegan calculados desde Controlador.reportes_datos().
Aquí solo se convierten a etiquetas y barras de Tkinter.
"""

from __future__ import annotations

import tkinter as tk
from collections.abc import Mapping, Sequence
from tkinter import ttk
from typing import cast

from ..tema import (
    FONDO, BLANCO, CARBON, MORADO, TURQUESA, BORDE,
    TEXTO_SECUNDARIO, TURQUESA_OSCURO,
)


class VistaReportes(ttk.Frame):
    """Muestra indicadores, ingresos y ranking sin acceder al modelo ni a SQLite."""

    _FONDO = FONDO
    _PANEL = BLANCO
    _TEXTO = CARBON
    _SECUNDARIO = TEXTO_SECUNDARIO
    _ESTADOS = (
        ("ABIERTA", "Abiertas"),
        ("EN_CURSO", "En curso"),
        ("CERRADA", "Cerradas"),
        ("CANCELADA", "Canceladas"),
    )
    _TIPOS = (
        ("ESC", "Escritorios"),
        ("SAL", "Salas de juntas"),
        ("CAB", "Cabinas"),
    )

    def __init__(self, padre: ttk.Notebook) -> None:
        """Prepara la vista y sus componentes gráficos.

        Args:
            padre (ttk.Notebook): Cuaderno que contiene la pestaña de reportes.
        """
        super().__init__(padre, padding=12)
        self._indicadores: dict[str, tk.StringVar] = {}
        self._configurar_barras()
        self._crear_componentes()

    def _configurar_barras(self) -> None:
        """Define estilos reutilizables de las barras de progreso.

        El color es una propiedad visual; los cálculos de ingresos y uso
        se realizan en el servicio, nunca en esta clase.
        """
        estilos = ttk.Style(self)
        for nombre, color in (
            ("Estados", TURQUESA),
            ("Ingresos", TURQUESA_OSCURO),
            ("Uso", MORADO),
        ):
            estilos.configure(
                f"{nombre}.Horizontal.TProgressbar",
                troughcolor="#E5EFEF",
                background=color,
                bordercolor="#E5EFEF",
                lightcolor=color,
                darkcolor=color,
                thickness=12,
            )

    def _crear_componentes(self) -> None:
        """Crea cabecera, tarjetas y contenedores de las tres gráficas."""
        # Un Canvas permite desplazarse si la ventana es pequeña y evita
        # cortar los estados o los elementos del ranking.
        self._canvas = tk.Canvas(
            self, background=self._FONDO, highlightthickness=0,
            borderwidth=0,
        )
        barra_vertical = ttk.Scrollbar(
            self, orient="vertical", command=self._canvas.yview
        )
        self._canvas.configure(yscrollcommand=barra_vertical.set)
        barra_vertical.pack(side="right", fill="y")
        self._canvas.pack(side="left", fill="both", expand=True)

        contenido = ttk.Frame(self._canvas)
        self._ventana_canvas = self._canvas.create_window(
            (0, 0), window=contenido, anchor="nw"
        )
        contenido.bind("<Configure>", self._ajustar_scroll)
        self._canvas.bind("<Configure>", self._ajustar_ancho)
        self._canvas.bind("<MouseWheel>", self._desplazar_rueda)

        ttk.Label(
            contenido, text="Indicadores del coworking",
            font=("Segoe UI", 16, "bold"),
        ).pack(anchor="w", pady=(0, 3))
        ttk.Label(
            contenido, text="Información calculada desde las reservaciones registradas",
            foreground=self._SECUNDARIO,
        ).pack(anchor="w", pady=(0, 12))

        tarjetas = ttk.Frame(contenido)
        tarjetas.pack(fill="x", pady=(0, 12))
        for i in range(4):
            tarjetas.columnconfigure(i, weight=1, uniform="tarjetas")

        for columna, (clave, titulo, nota) in enumerate((
            ("total", "Reservaciones", "Todos los estados"),
            ("cerradas", "Cerradas", "Reservaciones finalizadas"),
            ("ingresos", "Ingresos netos", "Solo cerradas · MXN"),
            ("promedio", "Ticket promedio", "Solo cerradas · MXN"),
        )):
            self._crear_tarjeta(tarjetas, columna, clave, titulo, nota)

        paneles = ttk.Frame(contenido)
        paneles.pack(fill="both", expand=True)
        paneles.columnconfigure(0, weight=1, uniform="graficas")
        paneles.columnconfigure(1, weight=1, uniform="graficas")
        paneles.rowconfigure(0, weight=1)
        paneles.rowconfigure(1, weight=1)

        self._panel_estados = self._crear_panel(
            paneles, "Reservaciones por estado", columna=0, fila=0
        )
        self._panel_ingresos = self._crear_panel(
            paneles, "Ingresos netos por tipo", columna=1, fila=0
        )
        self._panel_top = self._crear_panel(
            paneles, "Espacios con más días reservados", columna=0, fila=1,
            columnas=2,
        )

        ttk.Label(
            contenido,
            text=(
                "Ingresos: solo reservaciones cerradas. "
                "Días: todas las reservaciones, según el reporte del modelo."
            ),
            foreground=self._SECUNDARIO,
            font=("Segoe UI", 9),
        ).pack(anchor="w", pady=(8, 0))

    def _ajustar_scroll(self, _evento: tk.Event) -> None:
        """Actualiza el área desplazable cuando cambia el contenido."""
        self._canvas.configure(scrollregion=self._canvas.bbox("all"))

    def _ajustar_ancho(self, evento: tk.Event) -> None:
        """Adapta el ancho de la página al tamaño visible del Canvas."""
        self._canvas.itemconfigure(self._ventana_canvas, width=evento.width)

    def _desplazar_rueda(self, evento: tk.Event) -> None:
        """Desplaza la página al usar la rueda sobre el fondo del Canvas."""
        if evento.delta:
            self._canvas.yview_scroll(-int(evento.delta / 120), "units")

    def _crear_tarjeta(
        self, padre: ttk.Frame, columna: int, clave: str, titulo: str, nota: str
    ) -> None:
        """Crea una tarjeta de resumen vinculada a un StringVar.

        Args:
            padre (ttk.Frame): Contenedor de las tarjetas.
            columna (int): Posición horizontal de la tarjeta.
            clave (str): Identificador interno del indicador.
            titulo (str): Encabezado visible.
            nota (str): Explicación breve del indicador.
        """
        tarjeta = tk.Frame(
            padre, bg=self._PANEL, highlightbackground=BORDE,
            highlightthickness=1, padx=14, pady=10,
        )
        tarjeta.grid(row=0, column=columna, sticky="nsew", padx=(0, 8 if columna < 3 else 0))

        tk.Frame(
            tarjeta, bg=MORADO if clave == "promedio" else TURQUESA,
            height=3,
        ).pack(fill="x", pady=(0, 9))

        tk.Label(
            tarjeta, text=titulo, bg=self._PANEL, fg=self._SECUNDARIO,
            anchor="w", font=("Segoe UI", 10),
        ).pack(anchor="w")

        variable = tk.StringVar(value="—")
        self._indicadores[clave] = variable
        tk.Label(
            tarjeta, textvariable=variable, bg=self._PANEL, fg=self._TEXTO,
            anchor="w", font=("Segoe UI", 19, "bold"),
        ).pack(anchor="w", pady=(3, 1))

        tk.Label(
            tarjeta, text=nota, bg=self._PANEL, fg=self._SECUNDARIO,
            anchor="w", font=("Segoe UI", 8),
        ).pack(anchor="w")

    def _crear_panel(
        self,
        padre: ttk.Frame,
        titulo: str,
        columna: int,
        fila: int,
        columnas: int = 1,
    ) -> tk.Frame:
        """Construye un panel blanco y devuelve el contenedor de sus barras.

        Args:
            padre (ttk.Frame): Contenedor de las gráficas.
            titulo (str): Encabezado del panel.
            columna (int): Columna de la cuadrícula.
            fila (int): Fila de la cuadrícula.
            columnas (int): Número de columnas que abarca.

        Returns:
            tk.Frame: Contenedor que recibirá los renglones del gráfico.
        """
        panel = tk.Frame(
            padre, bg=self._PANEL, highlightbackground=BORDE,
            highlightthickness=1, padx=16, pady=12,
        )
        panel.grid(
            row=fila, column=columna, columnspan=columnas,
            sticky="nsew", padx=(0, 8 if columna == 0 and columnas == 1 else 0),
            pady=(0, 8 if fila == 0 else 0),
        )
        tk.Label(
            panel, text=titulo, bg=self._PANEL, fg=self._TEXTO,
            font=("Segoe UI", 12, "bold"),
        ).pack(anchor="w", pady=(0, 9))
        contenido = tk.Frame(panel, bg=self._PANEL)
        contenido.pack(fill="both", expand=True)
        return contenido

    def _mostrar_barras(
        self,
        contenedor: tk.Frame,
        filas: Sequence[tuple[str, float, str]],
        estilo: str,
    ) -> None:
        """Dibuja filas de barras proporcionales a su valor máximo.

        Args:
            contenedor (tk.Frame): Panel donde se muestran las barras.
            filas (Sequence[tuple[str, float, str]]): Etiqueta, magnitud y
                valor ya formateado para cada fila.
            estilo (str): Nombre de estilo ttk para las barras.
        """
        for widget in contenedor.winfo_children():
            widget.destroy()

        if not filas:
            tk.Label(
                contenedor, text="Sin datos para mostrar", bg=self._PANEL,
                fg=self._SECUNDARIO, font=("Segoe UI", 10),
            ).pack(anchor="w", pady=10)
            return

        maximo = max(1.0, *(valor for _, valor, _ in filas))
        for etiqueta, valor, texto_valor in filas:
            renglon = tk.Frame(contenedor, bg=self._PANEL)
            renglon.pack(fill="x", pady=(0, 3))

            encabezado = tk.Frame(renglon, bg=self._PANEL)
            encabezado.pack(fill="x", pady=(0, 3))
            tk.Label(
                encabezado, text=etiqueta, bg=self._PANEL, fg=self._TEXTO,
                font=("Segoe UI", 10),
            ).pack(side="left")
            tk.Label(
                encabezado, text=texto_valor, bg=self._PANEL, fg=self._TEXTO,
                font=("Segoe UI", 10, "bold"),
            ).pack(side="right")

            ttk.Progressbar(
                renglon,
                style=f"{estilo}.Horizontal.TProgressbar",
                maximum=maximo,
                value=max(0.0, valor),
                mode="determinate",
            ).pack(fill="x")

    def actualizar(self, datos: Mapping[str, object]) -> None:
        """Actualiza tarjetas y gráficas con datos preparados por el controlador.

        Args:
            datos (Mapping[str, object]): Conteos, ingresos, ranking y
                métricas calculadas en Controlador.reportes_datos().
        """
        conteo = cast(dict[str, int], datos["conteo_por_estado"])
        ingresos = cast(dict[str, float], datos["ingresos_por_tipo"])
        top = cast(list[tuple[str, int]], datos["top_espacios"])

        self._indicadores["total"].set(str(datos["total_reservaciones"]))
        self._indicadores["cerradas"].set(str(datos["reservaciones_cerradas"]))
        self._indicadores["ingresos"].set(f"${float(datos['ingresos_totales']):,.2f}")
        self._indicadores["promedio"].set(f"${float(datos['ticket_promedio']):,.2f}")

        self._mostrar_barras(
            self._panel_estados,
            [(nombre, float(conteo.get(clave, 0)), str(conteo.get(clave, 0)))
             for clave, nombre in self._ESTADOS],
            "Estados",
        )
        self._mostrar_barras(
            self._panel_ingresos,
            [(nombre, float(ingresos.get(clave, 0.0)),
              f"${ingresos.get(clave, 0.0):,.2f}")
             for clave, nombre in self._TIPOS],
            "Ingresos",
        )
        self._mostrar_barras(
            self._panel_top,
            [(f"{posicion}. {clave}", float(dias), f"{dias} días")
             for posicion, (clave, dias) in enumerate(top, start=1)],
            "Uso",
        )
