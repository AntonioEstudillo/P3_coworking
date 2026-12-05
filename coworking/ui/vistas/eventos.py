"""Vista de eventos del patrón Observer, con sondeo seguro mediante after()."""

from __future__ import annotations

import tkinter as tk
from tkinter import ttk

from ...app.controlador import Controlador
from ..tema import BLANCO, CARBON, MORADO, BORDE


class VistaEventos(ttk.Frame):
    """Consume eventos del controlador desde el hilo principal de Tkinter."""

    def __init__(self, padre: ttk.Notebook, controlador: Controlador) -> None:
        """Construye el panel de eventos e inicializa el estado del sondeo.

        Args:
            padre: Contenedor en el que se muestra la vista.
            controlador: Adaptador que proporciona eventos pendientes.
        """
        super().__init__(padre, padding=12)
        self.controlador = controlador
        self._after_id: str | None = None
        self._escuchando = False
        self.texto_eventos = tk.Text(
            self,
            font=("Consolas", 11),
            relief="flat",
            padx=16,
            pady=16,
            background=BLANCO,
            foreground=CARBON,
            insertbackground=CARBON,
            selectbackground=MORADO,
            selectforeground=BLANCO,
            highlightthickness=1,
            highlightbackground=BORDE,
            state="disabled",
        )
        self.texto_eventos.pack(fill="both", expand=True)

    def iniciar_escucha(self) -> None:
        """Inicia el sondeo de eventos una sola vez."""
        if self._escuchando:
            return
        self._escuchando = True
        self._consultar_eventos()

    def _agregar_mensaje(self, mensaje: str) -> None:
        """Inserta un mensaje en el área de texto sin permitir edición.

        Args:
            mensaje: Texto que debe añadirse al registro visible.
        """
        self.texto_eventos.configure(state="normal")
        self.texto_eventos.insert("end", mensaje + "\n")
        self.texto_eventos.see("end")
        self.texto_eventos.configure(state="disabled")

    def _consultar_eventos(self) -> None:
        """Lee los eventos y programa otra consulta si la vista sigue activa.

        Evita invocar comandos Tkinter una vez destruida la ventana.
        """
        self._after_id = None
        if not self._escuchando:
            return

        try:
            for mensaje in self.controlador.pendientes():
                self._agregar_mensaje(mensaje)
        except tk.TclError:
            # Tk ha sido destruido; no se puede volver a interactuar con él.
            self._escuchando = False
            return
        except Exception as exc:
            try:
                self._agregar_mensaje(f"Error al leer eventos: {exc}")
            except tk.TclError:
                self._escuchando = False
                return

        if self._escuchando:
            try:
                self._after_id = self.after(500, self._consultar_eventos)
            except tk.TclError:
                self._escuchando = False
                self._after_id = None

    def detener_escucha(self) -> None:
        """Detiene el sondeo y cancela cualquier llamada pendiente de after()."""
        self._escuchando = False
        identificador = self._after_id
        self._after_id = None
        if identificador is not None:
            try:
                self.after_cancel(identificador)
            except tk.TclError:
                # El widget puede estar destruido durante el cierre.
                pass
