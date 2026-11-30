"""E15. Oyentes de eventos (Observer) para desacoplar servicio y UI.

Referencias: jerarquia07.py (interfaz común vía ABC). ``queue.Queue`` es la
única biblioteca adicional (estándar) para pasar eventos entre hilos.
"""

import queue
from abc import ABC, abstractmethod

from coworking import eventos


class Oyente(ABC):
    """Interfaz de quien desea ser notificado."""

    @abstractmethod
    def notificar(self, evento: str, detalle: str) -> None:
        """Recibe un evento (``ALTA``, ``ESTADO``, ``CANCELACION``, ``ALERTA``...)."""


class OyenteMemoria(Oyente):
    """Guarda los eventos en una lista (pruebas y bitácora)."""

    def __init__(self) -> None:
        self.eventos: list[tuple[str, str]] = []

    def notificar(self, evento: str, detalle: str) -> None:
        """
        Almacena un evento recibido en memoria.

        Agrega a la lista de eventos una tupla que
        contiene el tipo de evento y su detalle.

        Conserva los eventos en el orden en que
        fueron recibidos.

        Args:
            evento (str): Tipo de evento recibido,
                como ALTA, ESTADO, CANCELACION o ALERTA.
            detalle (str): Información asociada al
                evento, como la clave de una reservación
                o de un socio.

        Returns:
            None: No devuelve ningún valor.
        """
        # TODO E15: implementar `OyenteMemoria.notificar`
        self.eventos.append((evento, detalle))


class OyenteCola(Oyente):
    """Deposita eventos en una cola segura; el hilo de la UI la vacía."""

    def __init__(self) -> None:
        self.cola: queue.Queue[tuple[str, str]] = queue.Queue()

    def notificar(self, evento: str, detalle: str) -> None:
        """
        Agrega un evento a la cola de notificaciones.

        Recibe el tipo de evento y su detalle,
        los agrupa en una tupla y los deposita
        en una cola segura para múltiples hilos.

        Los eventos podrán ser recuperados
        posteriormente mediante pendientes().

        Args:
            evento (str): Tipo de evento recibido,
                como ALTA, ESTADO, CANCELACION o ALERTA.
            detalle (str): Información relacionada
                con el evento, como la clave de una
                reservación o de un socio.

        Returns:
            None: No devuelve ningún valor.
        """
        # TODO E15: implementar `OyenteCola.notificar`
        self.cola.put((evento, detalle))

    def pendientes(self) -> list[tuple[str, str]]:
        """
        Recupera todos los eventos pendientes sin bloquear.

        Extrae los elementos disponibles en la cola
        utilizando get_nowait() y los almacena en
        una lista, conservando su orden de llegada.

        Cuando la cola queda vacía, captura la
        excepción queue.Empty y termina la extracción.

        Returns:
            list[tuple[str, str]]: Lista de eventos
                recuperados. Devuelve una lista vacía
                cuando no existen eventos pendientes.
        """
        """Extrae sin bloquear todos los eventos pendientes."""
        # TODO E15: implementar `OyenteCola.pendientes`
        eventos = []

        while True:
            try:
                evento = self.cola.get_nowait()
                eventos.append(evento)

            except queue.Empty:
                break

        return eventos
