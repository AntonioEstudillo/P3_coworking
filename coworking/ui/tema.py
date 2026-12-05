"""Paleta visual compartida por la interfaz Tkinter de P3_coworking.

Solo afecta a componentes gráficos. No modifica la lógica del controlador,
del servicio, del modelo ni de la persistencia.
"""

from __future__ import annotations

import tkinter as tk
from tkinter import ttk

# Colores de la aplicación.
TURQUESA = "#85CED1"
CARBON = "#373B3E"
MORADO = "#8B008B"

# Colores auxiliares neutros para lectura, bordes y superficies.
FONDO = "#F3F8F8"
BLANCO = "#FFFFFF"
BORDE = "#D4E2E2"
TEXTO_SECUNDARIO = "#5A696C"
TURQUESA_SUAVE = "#C5ECEE"
TURQUESA_OSCURO = "#47989B"
MORADO_SUAVE = "#F5E8F5"


def aplicar_tema(raiz: tk.Tk) -> None:
    """Configura el aspecto de ttk sin instalar bibliotecas externas.

    Args:
        raiz (tk.Tk): Ventana principal en la que se mostrarán los estilos.

    Notes:
        Se utiliza el tema ``clam`` porque permite personalizar fondos y
        bordes de manera más consistente que el tema nativo de Windows.
        Todas las clases ttk creadas después heredan estos estilos.
    """
    estilo = ttk.Style(raiz)
    estilo.theme_use("clam")

    estilo.configure("TFrame", background=FONDO)
    estilo.configure("TLabelframe", background=FONDO, bordercolor=BORDE,
                     relief="solid", padding=(8, 7))
    estilo.configure("TLabelframe.Label", background=FONDO,
                     foreground=CARBON, font=("Segoe UI", 10, "bold"))
    estilo.configure("TLabel", background=FONDO, foreground=CARBON,
                     font=("Segoe UI", 10))
    estilo.configure("Titulo.TLabel", background=FONDO, foreground=CARBON,
                     font=("Segoe UI", 20, "bold"))

    # Encabezado: el carbón aporta estructura y el turquesa jerarquía.
    estilo.configure("Cabecera.TFrame", background=CARBON)
    estilo.configure("Cabecera.TLabel", background=CARBON, foreground=BLANCO,
                     font=("Segoe UI", 20, "bold"))
    estilo.configure("SubtituloCabecera.TLabel", background=CARBON,
                     foreground=TURQUESA, font=("Segoe UI", 9))
    estilo.configure("Franja.TFrame", background=TURQUESA)

    # Navegación.
    estilo.configure("TNotebook", background=FONDO, bordercolor=BORDE,
                     tabmargins=(0, 3, 0, 0))
    estilo.configure("TNotebook.Tab", background="#E3EEEE", foreground=CARBON,
                     font=("Segoe UI", 10), padding=(17, 11),
                     bordercolor=BORDE, focuscolor=TURQUESA)
    estilo.map("TNotebook.Tab",
               background=[("selected", TURQUESA), ("active", TURQUESA_SUAVE)],
               foreground=[("selected", CARBON), ("active", CARBON)],
               expand=[("selected", (0, 2, 0, 0))])

    # Botones: el principal es turquesa con texto oscuro para mejor contraste.
    estilo.configure("TButton", background=BLANCO, foreground=CARBON,
                     bordercolor=BORDE, lightcolor=BLANCO, darkcolor=BORDE,
                     padding=(13, 8), font=("Segoe UI", 10), relief="flat")
    estilo.map("TButton",
               background=[("disabled", "#E8EEEE"),
                           ("pressed", TURQUESA), ("active", TURQUESA_SUAVE)],
               foreground=[("disabled", "#839092"), ("active", CARBON)])
    estilo.configure("Primario.TButton", background=TURQUESA, foreground=CARBON,
                     bordercolor=TURQUESA, lightcolor=TURQUESA,
                     darkcolor=TURQUESA_OSCURO, relief="flat",
                     padding=(14, 9), font=("Segoe UI", 10, "bold"))
    estilo.map("Primario.TButton",
               background=[("disabled", TURQUESA_SUAVE),
                           ("pressed", TURQUESA_OSCURO),
                           ("active", TURQUESA_SUAVE)],
               foreground=[("disabled", "#839092"), ("active", CARBON)])
    estilo.configure("Cabecera.TButton", background=BLANCO, foreground=CARBON,
                     bordercolor=BLANCO, padding=(14, 8),
                     font=("Segoe UI", 10, "bold"))
    estilo.map("Cabecera.TButton",
               background=[("active", TURQUESA_SUAVE),
                           ("pressed", TURQUESA)])
    estilo.configure("Acento.TButton", background=MORADO, foreground=BLANCO,
                     bordercolor=MORADO, padding=(13, 8),
                     font=("Segoe UI", 10, "bold"))
    estilo.map("Acento.TButton",
               background=[("active", "#A327A3"),
                           ("pressed", "#730073"),
                           ("disabled", "#E8D9E8")],
               foreground=[("disabled", "#786578")])

    # Entradas y desplegables.
    estilo.configure("TEntry", foreground=CARBON, fieldbackground=BLANCO,
                     bordercolor=BORDE, padding=(7, 6),
                     font=("Segoe UI", 10))
    estilo.map("TEntry", bordercolor=[("focus", TURQUESA_OSCURO)])
    estilo.configure("TCombobox", foreground=CARBON, fieldbackground=BLANCO,
                     background=BLANCO, bordercolor=BORDE, arrowcolor=CARBON,
                     padding=(7, 6), font=("Segoe UI", 10))
    estilo.map("TCombobox",
               fieldbackground=[("readonly", BLANCO), ("disabled", "#EBEEEE")],
               foreground=[("readonly", CARBON), ("disabled", "#839092")],
               bordercolor=[("focus", TURQUESA_OSCURO)],
               selectbackground=[("readonly", BLANCO)],
               selectforeground=[("readonly", CARBON)])

    # Tablas: encabezados carbón y selección
    estilo.configure("Treeview", background=BLANCO, fieldbackground=BLANCO,
                     foreground=CARBON, bordercolor=BORDE,
                     rowheight=27, font=("Segoe UI", 10))
    estilo.map("Treeview",
               background=[("selected", MORADO)],
               foreground=[("selected", BLANCO)])
    estilo.configure("Treeview.Heading", background=CARBON, foreground=BLANCO,
                     bordercolor=CARBON, padding=(11, 7),
                     font=("Segoe UI", 10, "bold"))
    estilo.map("Treeview.Heading",
               background=[("active", "#4A5155")],
               foreground=[("active", BLANCO)])
    estilo.configure("TSeparator", background=BORDE)
    estilo.configure("Vertical.TScrollbar", background="#DAE5E5",
                     troughcolor=FONDO, bordercolor=BORDE,
                     arrowcolor=CARBON)

    # Fondo ventana principal
    raiz.configure(background=FONDO)
