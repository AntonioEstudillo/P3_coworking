"""Interfaz de P3_coworking con Tkinter (etapa 2: alta de espacios).

Regla del proyecto: la UI solo importa coworking.app.controlador.
Ejecutar desde la raiz: py -3.13 -m coworking.ui.tk_app datos.db
"""

from __future__ import annotations

import sys
import tkinter as tk
from tkinter import messagebox, ttk

from ..app.controlador import Controlador, sesion_ui

from .vistas.inicio import VistaInicio
from .vistas.socios import VistaSocios
from .vistas.espacios import VistaEspacios
from .vistas.eventos import VistaEventos
from .vistas.reportes import VistaReportes
from ui.componentes.tabla import VistaTablas


class VentanaCoworking:
    """Organiza las vistas, mantiene su estilo y coordina su actualización."""

    def __init__(self, root: tk.Tk, controlador: Controlador) -> None:
        self.root = root
        self.controlador = controlador

        root.title("Coworking | Panel de administración")
        root.geometry("1100x720")
        root.minsize(850, 580)
        root.configure(bg="#f3f6fa")
        self._configurar_estilos()
        self._crear_pestanas()
        root.protocol("WM_DELETE_WINDOW", self.cerrar)

        self.actualizar()
        self.vista_eventos.iniciar_escucha()

    def configurar_estilos(self) -> None:
        """Aplica estilos ttk compartidos por todas las vistas."""

        estilos = ttk.Style(self.root)
        estilos.theme_use("clam")
        estilos.configure("TFrame", background="#f3f6fa")
        estilos.configure("TLabel", background="#f3f6fa", foreground="#1f2937")
        estilos.configure("Titulo.TLabel", font=("Segoe UI", 20, "bold"))
        estilos.configure("Treeview", rowheight=28, font=("Segoe UI", 10))
        estilos.configure("Treeview.Heading", font=("Segoe UI", 10, "bold"))
        estilos.configure("TNotebook.Tab", padding=(15, 9))
        estilos.configure(
            "Primario.TButton", padding=(14, 7),
            background="#156fcb", foreground="#ffffff",
        )
        estilos.map(
            "Primario.TButton",
            background=[("active", "#0e57a3"), ("pressed", "#0e57a3")],
        )

        def _crear_pestanas(self) -> None:
            """Construye Notebook e incorpora cada Frame especializado."""
            contenedor = ttk.Frame(
                self.root,
                padding=22,
            )

            contenedor.pack(fill="both", expand=True)

            cabecera = ttk.Frame(contenedor)
            cabecera.pack(fill="x", pady=(0,16))
            ttk.Label(cabecera, text="Panel Coworking", style="Titulo.label").pack(side="left")

            ttk.Button(
                cabecera, text="Actualizar datos", command=self.actualizar
            ).pack(side="right")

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
            self.vista_reservaciones = VistaReservaciones(self.pestanas)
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
                reportes = self.controlador.reportes()

                self.vista_espacios.actualizar(espacios)
                self.vista_socios.actualizar(socios)
                self.vista_reservaciones.actualizar(reservaciones)
                self.vista_inicio.actualizar(
                    espacios=len(espacios),
                    socios=len(socios),
                    reservaciones=len(reservaciones),
                )
                self.vista_reportes.actualizar(reportes)
            except Exception as exc:
                messagebox.showerror("Error al actualizar", str(exc), parent=self.root)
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
            # Segura si la ventana ya se cerró mediante el botón del sistema.
            if aplicacion.vista_eventos.winfo_exists():
                aplicacion.vista_eventos.detener_escucha()

if __name__ == "__main__":
    main()
