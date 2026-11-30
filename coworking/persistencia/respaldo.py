"""E14. Respaldo complementario con ``pickle``.

Referencias: persistencia02.py y persistencia03.py. Investigación del
estudiante: ``__getstate__``/``__setstate__`` (necesarios porque un
``threading.Lock`` no es serializable).
"""

import pickle
from pathlib import Path

from ..modelo.transaccion import Reservacion


def respaldar(ruta: str | Path, reservaciones: list[Reservacion]) -> int:
    """
    Guarda una lista de reservaciones en un archivo binario.

    Abre el archivo indicado en modo de escritura
    binaria y serializa la lista completa mediante
    pickle.dump().

    Utiliza el protocolo más reciente disponible
    en la versión de Python instalada.

    Args:
        ruta (str | Path): Ruta del archivo donde
            se almacenará el respaldo.
        reservaciones (list[Reservacion]): Lista de
            reservaciones que se desea respaldar.

    Returns:
        int: Cantidad de reservaciones guardadas
            correctamente en el archivo.

    Raises:
        OSError: Si ocurre un error al abrir
            o escribir el archivo.
        pickle.PicklingError: Si ocurre un error
            durante la serialización.
    """
    """Serializa la lista completa; devuelve cuántas se guardaron."""
    # TODO E14: implementar `respaldar`
    with Path(ruta).open('wb') as archivo:
        pickle.dump(reservaciones, archivo, protocol=pickle.HIGHEST_PROTOCOL)

    return len(reservaciones)


def restaurar(ruta: str | Path) -> list[Reservacion]:
    """
    Restaura una lista de reservaciones desde un archivo.

    Abre el archivo indicado en modo de lectura
    binaria y deserializa su contenido utilizando
    pickle.load().

    Verifica que el contenido sea una lista y que
    todos sus elementos sean instancias de Reservacion.

    Args:
        ruta (str | Path): Ruta del archivo de
            respaldo que se desea restaurar.

    Returns:
        list[Reservacion]: Lista de reservaciones
            reconstruidas desde el archivo.

    Raises:
        TypeError: Si el contenido no es una lista
            de objetos Reservacion.
        OSError: Si ocurre un error al abrir o
            leer el archivo.
        pickle.UnpicklingError: Si falla el proceso
            de deserialización.
        EOFError: Si el archivo está vacío o
            termina inesperadamente.
    """
    """Lee un respaldo previo.

    Raises:
        TypeError: si el contenido no es una lista de Reservacion.
    """
    # TODO E14: implementar `restaurar`
    with Path(ruta).open('rb') as archivo:
        datos = pickle.load(archivo)

    if not isinstance(datos, list) or not all(
            isinstance(reservacion, Reservacion)
            for reservacion in datos
    ):
        raise TypeError("El respaldo no es una lista de Reservacion")

    return datos
