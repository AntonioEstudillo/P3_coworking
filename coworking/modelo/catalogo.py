"""E09–E10. Catálogo (agregación) y tipos anidados/locales.

Referencias: construccion05.py (``*args`` y ``**kwargs``), demo.py (el todo
referencia partes que existen por sí mismas), jerarquia13.py (clase anidada),
p10_match.py (``match``).
"""

from .elemento import Espacio


class DirectorioEspacios:
    """Agregación de espacios: los contiene, pero no los crea ni los destruye."""

    def __init__(self, *espacios: Espacio) -> None:
        """
        Inicializa un directorio de espacios de coworking.

        Crea un diccionario privado para almacenar los
        espacios utilizando sus claves como identificadores.

        Si se proporcionan espacios inicialmente, delega
        su incorporación al método agregar(), que será
        responsable de validar los registros.

        Args:
            *espacios (Espacio): Cantidad variable de
                espacios que se desean incorporar al
                directorio.

        Raises:
            ValueError: Si agregar() detecta claves
                repetidas o espacios inválidos.
        """
        # TODO E09: implementar `DirectorioEspacios.__init__`
        self.__espacios: dict[str, Espacio] = {}

        if espacios:
            self.agregar(*espacios)

    def agregar(self, *espacios: Espacio) -> int:
        """
        Agrega uno o varios espacios al directorio.

        Valida que cada elemento sea una instancia de
        Espacio y que su clave no se encuentre registrada
        previamente ni repetida entre los nuevos elementos.

        Primero valida todos los espacios y después los
        incorpora al diccionario interno.

        Args:
            *espacios (Espacio): Espacios que se desean
                registrar en el directorio.

        Returns:
            int: Cantidad de espacios agregados.

        Raises:
            ValueError: Si algún elemento no es un Espacio
                válido o si existe una clave duplicada.
        """
        """Agrega uno o varios; rechaza claves repetidas. Devuelve cuántos agregó."""
        # TODO E09: implementar `DirectorioEspacios.agregar`
        nuevos: dict[str, Espacio] = {}

        for espacio in espacios:
            if not isinstance(espacio, Espacio):
                raise TypeError("El elemento debe de ser un espacio")

            if (
                espacio.clave in self.__espacios
                or espacio.clave in nuevos
            ):
                raise ValueError(f"Calve duplicada: {espacio.clave}")

            nuevos[espacio.clave] = espacio

        self.__espacios.update(nuevos)

        return len(nuevos)



    def obtener(self, clave: str) -> Espacio:
        """
        Obtiene un espacio registrado en el directorio.

        Busca el espacio utilizando su clave de
        identificación dentro del diccionario interno.

        Args:
            clave (str): Clave del espacio que se
                desea recuperar.

        Returns:
            Espacio: Instancia asociada a la clave
                proporcionada.

        Raises:
            KeyError: Si no existe un espacio registrado
                con la clave indicada.
        """
        """Raises: KeyError si no existe."""
        # TODO E09: implementar `DirectorioEspacios.obtener`
        return self.__espacios[clave]


    def quitar(self, clave: str) -> Espacio:
        """
        Elimina un espacio del directorio mediante su clave.

        Busca la clave indicada en el diccionario interno,
        elimina la entrada correspondiente y devuelve
        la instancia del espacio retirado.

        El espacio conserva su existencia independiente
        del directorio, de acuerdo con la relación
        de agregación.

        Args:
            clave (str): Identificador del espacio
                que se desea retirar.

        Returns:
            Espacio: Instancia del espacio eliminado
                del directorio.

        Raises:
            KeyError: Si la clave proporcionada no
                está registrada en el directorio.
        """
        # TODO E09: implementar `DirectorioEspacios.quitar`
        return self.__espacios.pop(clave)

    def todos(self) -> tuple[Espacio, ...]:
        """Vista inmutable en orden de inserción."""
        """
        Obtiene todos los espacios registrados en el directorio.

        Recupera los valores del diccionario interno y
        los convierte en una tupla, conservando el orden
        en que fueron incorporados.

        La tupla impide modificar directamente la
        colección de espacios desde el exterior.

        Returns:
            tuple[Espacio, ...]: Tupla con las instancias
                de espacios registradas, en orden de
                inserción. Si el directorio está vacío,
                devuelve una tupla vacía.
        """
        # TODO E09: implementar `DirectorioEspacios.todos`
        return tuple(self.__espacios.values())

    def __len__(self) -> int:
        """
        Obtiene la cantidad de espacios registrados.

        Consulta el número de elementos almacenados
        en el diccionario privado del directorio.

        Este método permite utilizar la función len()
        directamente sobre una instancia de
        DirectorioEspacios.

        Returns:
            int: Cantidad de espacios registrados
                actualmente en el directorio.
        """
        # TODO E09: implementar `DirectorioEspacios.__len__`
        return len(self.__espacios)

    def buscar(self, **criterios: object) -> list[Espacio]:
        """
        Busca espacios que cumplan los criterios indicados.

        Permite filtrar por tipo, texto contenido en
        el nombre y precio máximo. Cuando se proporcionan
        varios criterios, todos deben cumplirse.

        Args:
            **criterios (object): Criterios opcionales
                de búsqueda: tipo, texto y precio_max.

        Returns:
            list[Espacio]: Espacios que cumplen todos
                los criterios solicitados.

        Raises:
            ValueError: Si se proporciona un criterio
                de búsqueda desconocido.
        """
        # TODO E09: implementar `DirectorioEspacios.buscar`

        permitidos = {"tipo", "texto", "precio_max"}

        if not set(criterios).issubset(permitidos):
            raise ValueError("Criterio de búsqueda desconocido")

        resultado = list(self.__espacios.values())

        if "tipo" in criterios:
            resultado = [
                espacio for espacio in resultado
                if espacio.tipo == criterios["tipo"]
            ]

        if "texto" in criterios:
            texto = str(criterios["texto"]).casefold()

            resultado = [
                espacio for espacio in resultado
                if texto in espacio.nombre.casefold()
            ]

        if "precio_max" in criterios:
            resultado = [
                espacio for espacio in resultado
                if espacio.precio_base <= criterios["precio_max"]
            ]
        return resultado




    def ordenados(self, por: str = "nombre", descendente: bool = False) -> list[Espacio]:
        """
            Obtiene los espacios ordenados según un criterio.

            Permite ordenar los espacios por nombre, precio
            base o clave de identificación, tanto de manera
            ascendente como descendente.

            Utiliza expresiones lambda para definir la clave
            de ordenamiento correspondiente.

            Args:
                por (str): Criterio de ordenamiento.
                    Puede ser "nombre", "precio" o "clave".
                    Por defecto es "nombre".
                descendente (bool): Indica si el orden debe
                    ser descendente. Por defecto es False.

            Returns:
                list[Espacio]: Nueva lista con los espacios
                    ordenados según el criterio solicitado.

            Raises:
                ValueError: Si el criterio de ordenamiento
                    no es reconocido.
            """
        """Ordena por ``"nombre"``, ``"precio"`` o ``"clave"`` usando ``key=lambda``."""
        # TODO E09: implementar `DirectorioEspacios.ordenados`
        claves = {
            "nombre": lambda espacio: espacio.nombre.casefold(),
            "precio": lambda espacio: espacio.precio_base,
            "clave": lambda espacio: espacio.clave,
        }

        if por not in claves:
            raise ValueError(f"Criterio desconocido: {por}")

        return sorted(
            self.__espacios.values(),
            key=claves[por],
            reverse=descendente
        )

    def resumen_por_tipo(self) -> dict[str, int]:
        """
        Cuenta los espacios registrados según su tipo.

        Utiliza una clase local llamada Acumulador para
        contabilizar los espacios del directorio mediante
        su identificador de tipo.

        Returns:
            dict[str, int]: Diccionario que relaciona cada
                tipo de espacio con la cantidad registrada.
                Si no existen espacios, devuelve un
                diccionario vacío.
        """

        """Cuenta espacios por tipo usando una CLASE LOCAL como acumulador."""

        class Acumulador:
            """Clase local: sólo existe dentro de este método."""

            def __init__(self) -> None:
                """
                Inicializa el acumulador con un diccionario vacío.
                """
                self.cuentas: dict[str, int] = {}

            def sumar(self, tipo: str) -> None:
                """
                Incrementa el contador de un tipo de espacio.

                Args:
                    tipo (str): Identificador del tipo
                        de espacio que se contabilizará.
                """
                self.cuentas[tipo] = self.cuentas.get(tipo, 0) + 1

        # TODO E10: implementar `DirectorioEspacios.resumen_por_tipo`
        acumulador = Acumulador()

        for espacio in self.todos():
            acumulador.sumar(espacio.tipo)

        return acumulador.cuentas
