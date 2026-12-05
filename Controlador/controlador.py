"""Controlador del patrón MVC: conecta la Vista con el Modelo."""

from Controlador.factory import TableroFact


class ControladorBuscaminas:
    """Orquesta la comunicación y las reglas de flujo entre la Vista y el Modelo.

    La Vista solo llama a `new_game`, `descubrir_casilla` y `alternar_bandera`;
    el Modelo avisa a la Vista de sus cambios mediante el patrón Observer.
    """

    def __init__(self, vista, fabrica=TableroFact):
        """
        Args:
            vista: objeto con `set_modelo`, `construir_tablero` y `actualizar`.
            fabrica: objeto con `crear_tablero(nivel)`; inyectable para pruebas.
        """
        self.vista = vista
        self.fabrica = fabrica
        self.modelo = None
        self.nivel_actual = "Fácil"
        self.partida_iniciada = False   # True cuando ya se colocaron las minas
        self.juego_terminado = False

    def new_game(self, nivel: str = None) -> None:
        """Crea una partida nueva, del nivel indicado o del actual si es None."""
        if nivel is not None:
            self.nivel_actual = nivel

        # Evita que el tablero anterior siga notificando a la Vista.
        if self.modelo is not None:
            self.modelo.eliminar_observador(self.vista)

        self.modelo = self.fabrica.crear_tablero(self.nivel_actual)
        self.modelo.agregar_observador(self.vista)
        self.vista.set_modelo(self.modelo)

        self.partida_iniciada = False
        self.juego_terminado = False

        # La Vista dibuja la cuadrícula y reinicia reloj y banner.
        self.vista.construir_tablero(
            self.modelo.numero_filas,
            self.modelo.numero_columnas,
        )

    def alternar_bandera(self, fila: int, columna: int) -> None:
        """Coloca o quita una bandera; ignora la acción si la partida terminó."""
        if self.juego_terminado or self.modelo is None:
            return
        self.modelo.cambiar_bandera(fila, columna)

    def descubrir_casilla(self, fila: int, columna: int) -> None:
        """Descubre una casilla; ignora la acción si la partida terminó.

        Las minas se colocan en la primera jugada de descubrir, excluyendo
        la casilla elegida, así que el primer clic nunca pierde.
        """
        if self.juego_terminado or self.modelo is None:
            return

        if not self.partida_iniciada:
            self.partida_iniciada = True
            self.modelo.colocar_minas(fila_segura=fila, columna_segura=columna)

        self.modelo.descubrir(fila, columna)

        if self.modelo.fin_juego:
            self.juego_terminado = True