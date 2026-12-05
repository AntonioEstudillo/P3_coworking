"""Ventana principal modular de P3_coworking.

Ejecutar desde la raíz del proyecto:
    py -3.13 -m coworking.ui.tk_app datos.db

La UI solo se comunica con coworking.app.controlador.
"""

from __future__ import annotations

import sys
import tkinter as tk
from tkinter import messagebox, ttk

from ..app.controlador import Controlador, sesion_ui
from .tema import FONDO, aplicar_tema
from .vistas.espacios import VistaEspacios
from .vistas.eventos import VistaEventos
from .vistas.inicio import VistaInicio
from .vistas.reportes import VistaReportes
from .vistas.reservaciones import VistaReservaciones
from .vistas.socios import VistaSocios


class VentanaCoworking:
    """Organiza las vistas, mantiene su estilo y coordina su actualización."""

    def __init__(self, root: tk.Tk, controlador: Controlador) -> None:
        self.root = root
        self.controlador = controlador

        root.title("Coworking | Panel de administración")
        root.geometry("1100x720")
        root.minsize(850, 580)
        root.configure(bg=FONDO)
        self._configurar_estilos()
        self._crear_pestanas()
        root.protocol("WM_DELETE_WINDOW", self.cerrar)

        self.actualizar()
        self.vista_eventos.iniciar_escucha()

    def _configurar_estilos(self) -> None:
        """Delega toda la personalización de ttk al módulo de tema."""
        aplicar_tema(self.root)

    def _crear_pestanas(self) -> None:
        """Construye Notebook e incorpora cada Frame especializado."""
        contenedor = ttk.Frame(self.root, padding=22)
        contenedor.pack(fill="both", expand=True)

        cabecera = ttk.Frame(contenedor, style="Cabecera.TFrame", padding=(20, 15))
        cabecera.pack(fill="x")
        titulos = ttk.Frame(cabecera, style="Cabecera.TFrame")
        titulos.pack(side="left")
        ttk.Label(
            titulos, text="Panel de coworking", style="Cabecera.TLabel"
        ).pack(anchor="w")
        ttk.Label(
            titulos, text="ESPACIOS  ·  SOCIOS  ·  RESERVACIONES",
            style="SubtituloCabecera.TLabel",
        ).pack(anchor="w", pady=(2, 0))
        ttk.Button(
            cabecera, text="Actualizar datos", command=self.actualizar,
            style="Cabecera.TButton"
        ).pack(side="right")

        ttk.Frame(contenedor, height=4, style="Franja.TFrame").pack(
            fill="x", pady=(0, 14)
        )

        self.pestanas = ttk.Notebook(contenedor)
        self.pestanas.pack(fill="both", expand=True)

        self.vista_inicio = VistaInicio(
            self.pestanas, self.controlador, al_actualizar=self.actualizar
        )
        self.vista_espacios = VistaEspacios(
            self.pestanas, self.controlador, al_actualizar=self.actualizar
        )
        self.vista_socios = VistaSocios(
            self.pestanas, self.controlador, al_actualizar=self.actualizar
        )
        self.vista_reservaciones = VistaReservaciones(
            self.pestanas, self.controlador, al_actualizar=self.actualizar
        )
        self.vista_reportes = VistaReportes(self.pestanas)
        self.vista_eventos = VistaEventos(self.pestanas, self.controlador)

        for titulo, vista in (
            ("Resumen", self.vista_inicio),
            ("Espacios", self.vista_espacios),
            ("Socios", self.vista_socios),
            ("Reservaciones", self.vista_reservaciones),
            ("Reportes", self.vista_reportes),
            ("Eventos", self.vista_eventos),
        ):
            self.pestanas.add(vista, text=titulo)

    def actualizar(self) -> None:
        """Pide los datos al controlador y los entrega a la vista apropiada."""
        try:
            espacios = self.controlador.espacios()
            socios = self.controlador.socios()
            reservaciones = self.controlador.reservaciones()
            reportes = self.controlador.reportes_datos()

            self.vista_espacios.actualizar(espacios)
            self.vista_socios.actualizar(socios)
            self.vista_reservaciones.actualizar(reservaciones, socios, espacios)
            self.vista_inicio.actualizar(
                espacios=len(espacios),
                socios=len(socios),
                reservaciones=len(reservaciones),
            )
            self.vista_reportes.actualizar(reportes)
        except Exception as exc:
            messagebox.showerror(
                "Error al actualizar", str(exc), parent=self.root
            )

    def cerrar(self) -> None:
        """Detiene el sondeo de eventos y cierra la ventana principal."""
        self.vista_eventos.detener_escucha()
        self.root.destroy()


def main() -> None:
    """Inicia la sesión y el monitor, y abre la interfaz modular."""
    ruta_bd = sys.argv[1] if len(sys.argv) > 1 else "datos.db"
    with sesion_ui(ruta_bd) as controlador:
        ventana = tk.Tk()
        aplicacion = VentanaCoworking(ventana, controlador)
        controlador.iniciar_monitor(5.0)
        try:
            ventana.mainloop()
        finally:
            # No usar winfo_exists() después de destruir Tk.
            # detener_escucha() es segura incluso si ya se cerró la ventana.
            aplicacion.vista_eventos.detener_escucha()


if __name__ == "__main__":
    main()
