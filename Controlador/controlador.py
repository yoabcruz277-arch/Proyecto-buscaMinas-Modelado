from Controlador.factory import TableroFact

class ControladorBuscaminas:
    """Orquesta la comunicación y reglas de flujo entre la Vista y el Modelo."""

    def __init__(self, vista):
        self.vista = vista
        self.modelo = None
        self.nivel_actual = "Fácil"
        self.partida_iniciada = False
        self.juego_terminado = False

    def new_game(self, nivel: str = None) -> None:
        if nivel is not None:
            self.nivel_actual = nivel

        self.modelo = TableroFact.crear_tablero(self.nivel_actual)
        self.modelo.agregar_observador(self.vista)
        self.vista.set_modelo(self.modelo)

        self.partida_iniciada = False
        self.juego_terminado = False

        # Vista.construir_tablero recibe (filas, columnas) y reinicia el reloj y alertas
        self.vista.construir_tablero(
            self.modelo.numero_filas,
            self.modelo.numero_columnas,
        )

    def alternar_bandera(self, fila: int, columna: int) -> None:
        if self.juego_terminado or self.modelo is None:
            return

        if not self.partida_iniciada:
            self.partida_iniciada = True
            self.modelo.colocar_minas()

        self.modelo.cambiar_bandera(fila, columna)

    def descubrir_casilla(self, fila: int, columna: int) -> None:
        if self.juego_terminado or self.modelo is None:
            return

        if not self.partida_iniciada:
            self.partida_iniciada = True
            self.modelo.colocar_minas(fila_segura=fila, columna_segura=columna)

        self.modelo.descubrir(fila, columna)

        if self.modelo.fin_juego:
            self.juego_terminado = True