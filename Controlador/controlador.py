from Controlador.factory import TableroFact

class ControladorBuscaminas:
    "Ya este es el controlador por asi decirlo general entre Vista y Modelo"
    
    def __init__(self, vista):
        self.vista = vista
        self.modelo = None
        self.nivel_actual = "Fácil"
        self.partida_iniciada = False
        self.juego_terminado = False

    def iniciar_nueva_partida(self, nivel: str = None) -> None:
        if nivel is not None:
            self.nivel_actual = nivel

        self.modelo = TableroFact.crear_tablero(self.nivel_actual)
        self.modelo.agregar_observador(self.vista)

        self.partida_iniciada = False
        self.juego_terminado = False

        # Le pide a la Vista armar el tablero y poner el reloj en 0.
        self.vista.construir_tablero(
            self.modelo.numero_filas,
            self.modelo.numero_columnas,
            self.nivel_actual,
        )
        self.vista.reiniciar_temporizador()

    def manejar_clic_derecho(self, fila: int, columna: int) -> None:
        if self.juego_terminado or self.modelo is None:
            return

        # Si se pone una bandera tambien cuenta como primer movimiento.
        if not self.partida_iniciada:
            self.partida_iniciada = True
            self.modelo.colocar_minas()
            self.vista.iniciar_temporizador()

        self.modelo.cambiar_bandera(fila, columna)

    def manejar_clic_izquierdo(self, fila: int, columna: int) -> None:
        if self.juego_terminado or self.modelo is None:
            return

        # Primera jugada cuando se revela el primer cuadrado, se inicia el temp.
        if not self.partida_iniciada:
            self.partida_iniciada = True
            self.modelo.colocar_minas(fila_segura=fila, columna_segura=columna)
            self.vista.iniciar_temporizador()

        self.modelo.descubrir(fila, columna)
        self._verificar_fin_juego()

    def _verificar_fin_juego(self) -> None:
        if self.modelo.fin_juego:
            self.juego_terminado = True
            self.vista.detener_temporizador()