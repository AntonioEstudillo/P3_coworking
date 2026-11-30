"""E15–E16 y E12. Fachada única del dominio Espacio de coworking.

Referencias: p23_contexto3.py (``__enter__``/``__exit__``), jerarquia13.py
(clase anidada ``Monitor``), thread07.py (hilo como clase), construccion09.py.
"""

import threading
from collections.abc import Callable
from datetime import date
from pathlib import Path
from types import TracebackType
from typing import ClassVar

from pygments.lexers import factor

from ..concurrencia.tarea import TareaPeriodica
from ..eventos.oyentes import Oyente
from ..modelo import elemento
from ..modelo.actor import Socio
from ..modelo.catalogo import DirectorioEspacios
from ..modelo.elemento import Espacio
from ..modelo.transaccion import Reservacion
from ..persistencia import respaldo
from ..persistencia.conexion import abrir
from ..persistencia.repositorios import (
    RepositorioEspacio,
    RepositorioReservacion,
    RepositorioSocio,
)


class ServicioCoworking:
    """Fachada: casos de uso, eventos, monitor y reportes."""

    PLAZO: ClassVar[int] = 1
    """Días máximos que una reservacion puede permanecer EN_CURSO."""

    class Monitor(TareaPeriodica):
        """Hilo vigilante: clase anidada con referencia explícita a su servicio."""

        def __init__(self, servicio: "ServicioCoworking", periodo: float) -> None:
            """
            Inicializa el monitor periódico del servicio.

            Configura el hilo mediante el constructor de
            TareaPeriodica, almacena una referencia al
            servicio supervisado e inicializa el contador
            de ejecuciones.

            Args:
                servicio (ServicioCoworking): Instancia del
                    servicio cuyas reservaciones supervisará
                    el monitor.
                periodo (float): Intervalo en segundos entre
                    las ejecuciones periódicas del monitor.
            """
            # TODO E12: implementar `ServicioCoworking.Monitor.__init__`
            super().__init__(periodo=periodo, nombre= "Monitor")

            self._servicio = servicio
            self.ejecuciones = 0

        def ejecutar(self) -> None:
            """
            Ejecuta una revisión periódica del servicio.

            Invoca el método revisar() de la instancia de
            ServicioCoworking asociada al monitor y aumenta
            el contador de ejecuciones realizadas.

            Este método es invocado por el ciclo definido
            en TareaPeriodica.run().

            Returns:
                None: No devuelve ningún valor.
            """
            # TODO E12: implementar `ServicioCoworking.Monitor.ejecutar`
            self._servicio.revisar()
            self.ejecuciones += 1

    def __init__(
        self,
        ruta_bd: str = ":memory:",
        reloj: Callable[[], date] = date.today,
    ) -> None:
        """``reloj`` inyectable para pruebas deterministas."""
        self._ruta_bd = ruta_bd
        self._reloj = reloj
        self._oyentes: list[Oyente] = []
        self._candado = threading.Lock()
        self._monitor: ServicioCoworking.Monitor | None = None
        self.catalogo = DirectorioEspacios()

    # ---------------------------------------------------------------- ciclo de vida
    def __enter__(self) -> "ServicioCoworking":
        """
        Inicializa los recursos del servicio de coworking.

        Abre la conexión SQLite, crea los repositorios
        de espacios, socios y reservaciones, y carga
        los espacios almacenados en el catálogo.

        Permite utilizar el servicio como administrador
        de contexto mediante la sentencia with.

        Returns:
            ServicioCoworking: La propia instancia del
                servicio con sus recursos inicializados.

        Raises:
            sqlite3.Error: Si ocurre un error al abrir
                o consultar la base de datos.
        """
        # TODO E15: implementar `ServicioCoworking.__enter__`
        self._con = abrir(self._ruta_bd)

        self._repo_espacios = RepositorioEspacio(self._con)

        self._repo_socios = RepositorioSocio(self._con)

        self._repo_reservaciones = RepositorioReservacion(
            self._con,
            self._repo_espacios,
            self._repo_socios,
        )

        self.catalogo = DirectorioEspacios(
            *self._repo_espacios.todos()
        )

        return self

    def __exit__(
        self,
        tipo: type[BaseException] | None,
        valor: BaseException | None,
        traza: TracebackType | None,
    ) -> None:
        """
        Libera los recursos utilizados por el servicio.

        Detiene el monitor periódico, si está activo,
        y cierra la conexión SQLite al finalizar el
        bloque de contexto.

        Garantiza el cierre de la conexión incluso
        si ocurre un error durante la detención del
        monitor.

        No suprime las excepciones producidas dentro
        del bloque with.

        Args:
            tipo (type[BaseException] | None): Tipo de
                excepción ocurrida, si existe.
            valor (BaseException | None): Excepción
                producida durante la ejecución.
            traza (TracebackType | None): Traza de la
                excepción, si está disponible.

        Returns:
            None: No devuelve ningún valor.
        """
        # TODO E15: implementar `ServicioCoworking.__exit__`
        try:
            self.detener_monitor()
        finally:
            self._con.close()

    # ---------------------------------------------------------------- eventos
    def suscribir(self, oyente: Oyente) -> None:
        """
        Registra un observador para recibir eventos del servicio.

        Agrega el oyente a la lista de observadores
        registrados, utilizando un candado para
        proteger el acceso concurrente.

        Evita registrar el mismo oyente más de una vez,
        de modo que una notificación no se envíe
        repetidamente a la misma suscripción.

        Args:
            oyente (Oyente): Observador que desea
                recibir las notificaciones del servicio.

        Returns:
            None: No devuelve ningún valor.
        """

        # TODO E15: implementar `ServicioCoworking.suscribir`

        with self._candado:
            if oyente not in self._oyentes:
                self._oyentes.append(oyente)


    def _emitir(self, evento: str, detalle: str) -> None:
        """
        Notifica un evento a todos los observadores registrados.

        Obtiene una copia de la lista de oyentes bajo
        la protección de un candado para evitar problemas
        de acceso concurrente.

        Posteriormente, recorre la copia y llama al
        método notificar() de cada observador.

        Las notificaciones se realizan fuera del
        bloqueo para evitar mantener el candado
        ocupado durante la ejecución de los oyentes.

        Args:
            evento (str): Tipo de evento que se desea
                emitir, como ALTA, ESTADO, CANCELACION
                o ALERTA.
            detalle (str): Información relacionada
                con el acontecimiento.

        Returns:
            None: No devuelve ningún valor.
        """
        # TODO E15: implementar `ServicioCoworking._emitir`
        with self._candado:
            oyentes = self._oyentes

        for oyente in oyentes:
            oyente.notificar(evento, detalle)

    # ---------------------------------------------------------------- casos de uso
    def registrar_espacio(self, espacio: Espacio) -> None:
        """
        Registra un espacio en el sistema de coworking.

        Guarda el espacio en la base de datos SQLite
        mediante su repositorio y posteriormente
        lo incorpora al catálogo de espacios.

        Una vez registrado, emite un evento ALTA
        para notificar a los observadores suscritos.

        Args:
            espacio (Espacio): Espacio que se desea
                registrar. Puede ser un Escritorio,
                una SalaJuntas o una Cabina.

        Returns:
            None: No devuelve ningún valor.

        Raises:
            sqlite3.Error: Si ocurre un error al
                almacenar el espacio en SQLite.
            ValueError: Si el catálogo rechaza el
                registro por una clave duplicada,
                según su implementación.
        """
        # TODO E15: implementar `ServicioCoworking.registrar_espacio`
        self._repo_espacios.guardar(espacio)

        self.catalogo.agregar(espacio)

        self._emitir("ALTA", espacio.clave)

    def registrar_socio(self, socio: Socio) -> None:
        """
        Registra un socio en el sistema de coworking.

        Guarda la información del socio mediante
        el repositorio de socios y posteriormente
        emite un evento ALTA para notificar a los
        observadores registrados.

        Args:
            socio (Socio): Socio que se desea registrar,
                incluyendo su clave, nombre, correo
                y nivel de membresía.

        Returns:
            None: No devuelve ningún valor.

        Raises:
            sqlite3.Error: Si ocurre un error durante
                el almacenamiento del socio en SQLite.
        """
        # TODO E15: implementar `ServicioCoworking.registrar_socio`
        self._repo_socios.guardar(socio)

        self._emitir("ALTA", socio.clave)

    def socios(self) -> list[Socio]:
        """
        Recupera todos los socios registrados en el sistema.

        Consulta el repositorio de socios para obtener
        las instancias almacenadas en SQLite.

        Delega la recuperación y reconstrucción de los
        objetos al método RepositorioSocio.todos().

        Returns:
            list[Socio]: Lista de socios registrados.
                Devuelve una lista vacía si no existen
                socios almacenados.

        Raises:
            sqlite3.Error: Si ocurre un error durante
                la consulta a la base de datos.
        """
        # TODO E15: implementar `ServicioCoworking.socios`
        return self._repo_socios.todos()

    def abrir(self, clave_socio: str) -> Reservacion:
        """
        Abre una nueva reservación para un socio registrado.

        Busca al socio mediante su clave utilizando el
        repositorio correspondiente.

        Si el socio existe, crea una reservación con
        la fecha del reloj inyectado y la almacena
        en SQLite.

        Posteriormente, emite un evento de alta y
        devuelve la reservación creada.

        Args:
            clave_socio (str): Identificador del socio
                para quien se abrirá la reservación.

        Returns:
            Reservacion: Nueva reservación creada y
                almacenada en la base de datos.

        Raises:
            ValueError: Si no existe un socio con
                la clave proporcionada.
            sqlite3.Error: Si ocurre un error al
                guardar la reservación.
        """
        """Abre una reservacion con la fecha del reloj inyectado."""
        # TODO E15: implementar `ServicioCoworking.abrir`
        socio = self._repo_socios.obtener(clave_socio)

        if socio is None:
            raise ValueError(f"No existe un socio con {clave_socio}")

        reservacion = Reservacion(
            socio=socio,
            fecha=self._reloj()
        )

        self._repo_reservaciones.guardar(reservacion)

        self._emitir("ALTA", reservacion.clave)

        return reservacion

    def agregar_linea(self, clave_reservacion: str, clave_espacio: str, dias: int) -> Reservacion:
        """
        Agrega una línea a una reservación existente.

        Recupera la reservación y el espacio mediante
        sus claves. Posteriormente, agrega el espacio
        durante los días indicados y guarda la
        reservación actualizada en SQLite.

        La validación de los días y del estado de
        la reservación se delega al modelo.

        Args:
            clave_reservacion (str): Identificador de
                la reservación que se desea modificar.
            clave_espacio (str): Identificador del
                espacio que se desea agregar.
            dias (int): Cantidad de días de uso.

        Returns:
            Reservacion: Reservación actualizada con
                la nueva línea.

        Raises:
            KeyError: Si no existe la reservación
                o el espacio solicitado.
            ValueError: Si los días son inválidos
                o la reservación no permite cambios.
            sqlite3.Error: Si falla el almacenamiento
                de los cambios.
        """
        # TODO E15: implementar `ServicioCoworking.agregar_linea`
        reservacion = self._repo_reservaciones.obtener(clave_reservacion)
        if reservacion is None:
            raise ValueError(f"No existe un reservacion {clave_reservacion}")

        espacio = self._repo_espacios.obtener(clave_espacio)

        reservacion.agregar(espacio, dias)

        self._repo_reservaciones.guardar(reservacion)

        return reservacion

    def cambiar_estado(self, clave_reservacion: str, nuevo: str) -> Reservacion:
        """
        Cambia el estado de una reservación existente.

        Recupera la reservación mediante su clave y
        solicita al modelo que aplique la transición
        correspondiente.

        Si la transición es válida, guarda los cambios
        en SQLite y emite un evento ESTADO para
        notificar a los observadores registrados.

        Args:
            clave_reservacion (str): Identificador de
                la reservación que se desea modificar.
            nuevo (str): Nuevo estado de la reservación.

        Returns:
            Reservacion: Reservación con su estado
                actualizado y almacenado en SQLite.

        Raises:
            KeyError: Si no existe la reservación
                solicitada.
            ValueError: Si la transición de estado
                no está permitida por el modelo.
            sqlite3.Error: Si ocurre un error al
                guardar los cambios en SQLite.
        """
        # TODO E15: implementar `ServicioCoworking.cambiar_estado`
        reservacion = self._repo_reservaciones.obtener(clave_reservacion)

        if reservacion is None:
            raise KeyError(f"No existe un reservacion {clave_reservacion}")

        reservacion.cambiar_estado(nuevo)

        self._repo_reservaciones.guardar(reservacion)

        self._emitir("ESTADO", reservacion.clave)
        return reservacion

    def reservaciones(self, estado: str | None = None) -> list[Reservacion]:
        """
        Recupera las reservaciones registradas en el sistema.

        Consulta todas las reservaciones mediante el
        repositorio correspondiente.

        Si se proporciona un estado, filtra las
        reservaciones y devuelve únicamente aquellas
        cuyo estado coincide con el solicitado.

        Si el estado es None, devuelve todas las
        reservaciones sin aplicar ningún filtro.

        Args:
            estado (str | None): Estado por el cual
                se desea filtrar. Si es None,
                devuelve todas las reservaciones.

        Returns:
            list[Reservacion]: Lista de reservaciones
                que cumplen con el filtro solicitado.
                Devuelve una lista vacía si no
                existen coincidencias.

        Raises:
            sqlite3.Error: Si ocurre un error durante
                la consulta a la base de datos.
        """

        """Todas o sólo las del estado indicado."""
        # TODO E15: implementar `ServicioCoworking.reservaciones`
        reservaciones = self._repo_reservaciones.todos()

        if estado is None:
            return reservaciones

        return [
            reservacion
            for reservacion in reservaciones
            if reservacion.estado == estado
        ]

    def _requerir(self, clave: str) -> Reservacion:
        """
        Recupera una reservación y verifica su existencia.

        Busca la reservación mediante el repositorio.
        Si no existe un registro asociado a la clave,
        genera una excepción KeyError.

        Args:
            clave (str): Identificador de la
                reservación que se desea recuperar.

        Returns:
            Reservacion: Reservación correspondiente
                a la clave proporcionada.

        Raises:
            KeyError: Si no existe una reservación
                con la clave indicada.
            sqlite3.Error: Si ocurre un error durante
                la consulta a SQLite.
        """
        # TODO E15: implementar `ServicioCoworking._requerir`
        reservacion = self._repo_reservaciones.obtener(clave)

        if reservacion is None:
            raise KeyError(f"No existe un reservacion {clave}")

        return reservacion

    # ---------------------------------------------------------------- monitor
    def revisar(self) -> tuple[int, int]:
        """
        Revisa las reservaciones y aplica las reglas del monitor.

        Cancela las reservaciones abiertas que no tienen
        líneas y poseen al menos un día de antigüedad.

        También detecta reservaciones en curso que superan
        el plazo permitido y emite una alerta única,
        persistiendo el indicador alertada.

        Protege las operaciones sobre las reservaciones
        mediante un candado y emite los eventos después
        de liberar la sección crítica.

        Returns:
            tuple[int, int]: Cantidad de reservaciones
                canceladas y cantidad de alertas emitidas.
        """
        """Reglas del monitor; devuelve (canceladas, alertas emitidas).

        1. ABIERTA sin líneas con antigüedad >= 1 día → CANCELADA.
        2. EN_CURSO con antigüedad > PLAZO y sin alerta previa → alerta ÚNICA
           (el indicador ``alertada`` se persiste).
        """
        # TODO E12: implementar `ServicioCoworking.revisar`
        hoy = self._reloj()

        canceladas = 0
        alertas = 0
        eventos: list[tuple[[str, str]]] = []

        with self._candado:
            repositorio = RepositorioReservacion(
                self._con,
                RepositorioEspacio(self._con),
                RepositorioSocio(self._con)
            )

            for reservacion in repositorio.todos():
                dias = reservacion.antiguedad(hoy)

                if (
                    reservacion.estado == Reservacion.ABIERTA
                    and not reservacion.lineas
                    and dias >= 1
                ):
                    reservacion.cambiar_estado(Reservacion.CANCELADA)

                    repositorio.guardar(reservacion)

                    canceladas += 1

                    eventos.append(("CANCELACION", reservacion.clave))

                elif(
                    reservacion.estado == Reservacion.EN_CURSO
                    and dias > self.PLAZO
                    and not reservacion.alertada
                ):
                    reservacion.alertada = True

                    repositorio.guardar(reservacion)

                    alertas += 1
                    eventos.append(("ALERTA", reservacion.clave))

        for tipo, detalle in eventos:
            self._emitir(tipo, detalle)

        return canceladas, alertas


    def iniciar_monitor(self, periodo: float = 60.0) -> None:
        """
        Crea e inicia el monitor periódico del servicio.

        Comprueba si ya existe un monitor activo para
        evitar iniciar múltiples hilos simultáneamente.

        Si no existe un monitor activo, crea una nueva
        instancia de la clase anidada Monitor, la asocia
        al servicio e inicia su ejecución mediante start().

        La operación se protege mediante el candado
        del servicio.

        Args:
            periodo (float): Intervalo en segundos entre
                las ejecuciones del monitor.
                Por defecto es 60.0.

        Returns:
            None: No devuelve ningún valor.
        """
        # TODO E12: implementar `ServicioCoworking.iniciar_monitor`
        with self._candado:
            if self._monitor is not None and self._monitor.is_alive():
                return

            self._monitor = self.Monitor(self, periodo)
            self._monitor.start()

    def detener_monitor(self) -> None:
        """
        Solicita la detención del monitor periódico.

        Obtiene una referencia al monitor asociado al
        servicio mientras protege el acceso mediante
        el candado.

        Posteriormente, solicita su detención
        cooperativa fuera de la sección crítica,
        evitando mantener el candado adquirido
        mientras se espera la finalización del hilo.

        Si no existe un monitor, no realiza ninguna
        operación.

        Returns:
            None: No devuelve ningún valor.
        """
        # TODO E12: implementar `ServicioCoworking.detener_monitor`

        with self._candado:
            monitor = self._monitor

        if monitor is not None:
            monitor.detener()


    @property
    def monitor(self) -> "ServicioCoworking.Monitor | None":
        return self._monitor

    # ---------------------------------------------------------------- respaldo
    def respaldar(self, ruta: str | Path) -> int:
        """
        Genera un respaldo de todas las reservaciones.

        Recupera las reservaciones disponibles mediante
        el método reservaciones() del servicio y delega
        su serialización a la función respaldar() del
        módulo de persistencia.

        Args:
            ruta (str | Path): Ruta del archivo binario
                donde se guardarán las reservaciones.

        Returns:
            int: Cantidad de reservaciones respaldadas.

        Raises:
            OSError: Si ocurre un error al crear o
                escribir el archivo.
            pickle.PicklingError: Si falla la
                serialización de los objetos.
        """
        # TODO E14: implementar `ServicioCoworking.respaldar`
        reservaciones = self.reservaciones()

        return respaldo.respaldar(ruta, reservaciones)

    # ---------------------------------------------------------------- reportes
    def conteo_por_estado(self) -> dict[str, int]:
        """
        Cuenta las reservaciones agrupadas por su estado.

        Inicializa un diccionario con los cuatro estados
        posibles de una reservación y sus contadores
        en cero.

        Posteriormente, recorre las reservaciones
        registradas e incrementa el contador que
        corresponde al estado de cada una.

        Returns:
            dict[str, int]: Diccionario que relaciona
                cada estado con el número de
                reservaciones correspondientes.

                Los cuatro estados siempre están
                presentes, incluso cuando su
                contador es cero.
        """
        """Número de reservaciones por estado (los 4 estados siempre presentes)."""
        # TODO E16: implementar `ServicioCoworking.conteo_por_estado`
        conteo = {
            Reservacion.ABIERTA: 0,
            Reservacion.EN_CURSO: 0,
            Reservacion.CERRADA: 0,
            Reservacion.CANCELADA: 0
        }

        for reservacion in self.reservaciones():
            conteo[reservacion.estado] += 1

        return conteo

    def ingresos_por_tipo(self) -> dict[str, float]:
        """
        Calcula los ingresos agrupados por tipo de espacio.

        Considera únicamente las reservaciones cerradas.
        Para cada línea, calcula el importe neto después
        de aplicar el descuento correspondiente al socio.

        Acumula los ingresos según el tipo de espacio
        y redondea los resultados a dos decimales.

        Returns:
            dict[str, float]: Diccionario donde cada
                clave es un tipo de espacio (ESC, SAL
                o CAB) y cada valor representa sus
                ingresos netos.

                Solo incluye tipos que aparecen en
                las líneas de reservaciones cerradas.
        """
        """Suma de importes de reservaciones CERRADAS agrupada por tipo de espacio."""
        # TODO E16: implementar `ServicioCoworking.ingresos_por_tipo`
        ingresos: dict[str, float] = {}
        for reservacion in self.reservaciones(Reservacion.CERRADA):
            factor_neto = 1.0 - reservacion.socio.descuento()

            for linea in reservacion.lineas:
                tipo = linea.espacio.tipo

                importe_neto = linea.importe() * factor_neto
                ingresos[tipo] = (ingresos.get(tipo, 0) + importe_neto)

        return {
            tipo: round(importe, 2)
            for tipo, importe in ingresos.items()
        }

    def top_espacios(self, n: int = 3) -> list[tuple[str, int]]:
        """
        Obtiene los espacios con más días acumulados.

        Recorre todas las reservaciones y suma los días
        registrados para cada espacio, utilizando su
        clave como identificador.

        Ordena los resultados de forma descendente
        por cantidad de días y devuelve los primeros n.

        En caso de empate, ordena las claves
        alfabéticamente para obtener un resultado
        determinista.

        Args:
            n (int): Número máximo de espacios que
                se desea recuperar. Por defecto es 3.

        Returns:
            list[tuple[str, int]]: Lista de tuplas
                formadas por la clave del espacio
                y sus días acumulados.

                Devuelve una lista vacía cuando no
                existen líneas o cuando n es menor
                o igual a cero.
        """
        """Los ``n`` espacios más usados (clave, días acumulados), descendente."""
        # TODO E16: implementar `ServicioCoworking.top_espacios`
        dias_por_espacio: dict[str, int] = {}

        for reservacion in self.reservaciones():
            for linea in reservacion.lineas:
                clave = linea.espacio.clave

                dias_por_espacio[clave] = dias_por_espacio.get(clave, 0) +linea.dias

        ordenados = sorted(dias_por_espacio.items(), key=lambda elemento: (-elemento[1], elemento[0]))

        return ordenados[:max(n,0)]

    def ticket_promedio(self) -> float:
        """
        Calcula el importe promedio de las reservaciones cerradas.

        Recupera las reservaciones cuyo estado es CERRADA
        y suma sus importes finales, incluyendo los
        descuentos correspondientes.

        Si no existen reservaciones cerradas, devuelve
        cero para evitar una división entre cero.

        Returns:
            float: Promedio de los totales de las
                reservaciones cerradas, redondeado
                a dos decimales.

                Devuelve 0.0 si no existen
                reservaciones cerradas.
        """
        """Promedio del total de las reservaciones CERRADAS (0.0 si no hay)."""
        # TODO E16: implementar `ServicioCoworking.ticket_promedio`
        cerradas = self.reservaciones(Reservacion.CERRADA)

        if not cerradas:
            return 0.0

        suma_totales = sum(
            reservacion.total()
            for reservacion in cerradas
        )

        return round(suma_totales / len(cerradas), 2)


