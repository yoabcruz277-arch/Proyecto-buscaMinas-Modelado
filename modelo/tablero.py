import random
from modelo.casilla import Casilla 
from Controlador.obs import Sujeto

class tablero(Sujeto):
    """
    Clase que representa el tablero del juego Buscaminas y controla su estado y reglas.

    Atributos:
        numero_filas (int): Cantidad de filas que tendra el tablero.
        numero_columnas (int): Cantidad de columnas que tendra el tablero.
        numero_minas (int): Numero total de minas ocultas.
        fin_juego (bool): Indica si la partida ya termino.
        victoria (bool): Indica si el jugador gano la partida.
        casillas (list[list[Casilla]]): Matriz bidimensional de objetos Casilla.
    """
    def __init__(self, filas, columnas, minas):
        """
        Inicializa el tablero validando sus dimensiones y creando la matriz de casillas.
        """
        super().__init__()
        if not (filas > 0 and columnas > 0 and 0 < minas < filas * columnas):
            raise ValueError("Las DIMENSIONES del tablero son INVALIDAS o el NUMERO de MINAS sobrepasa el total de casillas")
        self.numero_minas = minas
        self.numero_filas = filas
        self.numero_columnas = columnas
        self.fin_juego = False
        self.victoria = False
        self.casillas = []
        for i in range(self.numero_filas):
            fila_actual = []
            for j in range(self.numero_columnas):
                fila_actual.append(Casilla())
            self.casillas.append(fila_actual)

    def _obtener_vecinos(self, fila, columna):
        """
        Metodo que devuelve una lista con las coordenadas (fila, columna) validas de las casillas vecinas.
        """
        if not (0 <= fila < self.numero_filas and 0 <= columna < self.numero_columnas):
            raise IndexError("La casilla esta fuera del rango del tablero")
        vecinos = []
        for desplazamiento_fila in [-1, 0, 1]:
            for desplazamiento_columna in [-1, 0, 1]:
                if desplazamiento_fila == 0 and desplazamiento_columna == 0:
                    continue

                fila_vecina = fila + desplazamiento_fila
                columna_vecina = columna + desplazamiento_columna

                if 0 <= fila_vecina < self.numero_filas and 0 <= columna_vecina < self.numero_columnas:
                    vecinos.append((fila_vecina, columna_vecina))

        return vecinos

    def colocar_minas(self, fila_segura: int = None, columna_segura: int = None, coordenadas_fijas: list[tuple[int, int]] = None):
        """
        Metodo que distribuye las minas de forma aleatoria (evitando la casilla segura) o en coordenadas fijas.
        """
        if coordenadas_fijas is not None:
            if len(coordenadas_fijas) != self.numero_minas:
                raise ValueError("La cantidad de coordenadas fijas no coincide con numero_minas.")

            for fila, columna in coordenadas_fijas:
                if not (0 <= fila < self.numero_filas and 0 <= columna < self.numero_columnas):
                    raise ValueError("Una coordenada fija esta fuera de los limites del tablero.")
                self.casillas[fila][columna].hay_mina = True
        else:
            coordenadas_disponibles = []
            for fila in range(self.numero_filas):
                for columna in range(self.numero_columnas):
                    if (fila, columna) != (fila_segura, columna_segura):
                        coordenadas_disponibles.append((fila, columna))

            minas_elegidas = random.sample(coordenadas_disponibles, self.numero_minas)
            for fila, columna in minas_elegidas:
                self.casillas[fila][columna].hay_mina = True

        self._contar_minas_vecinas()

    def _contar_minas_vecinas(self):
        """
        Metodo que calcula y asigna el numero de minas vecinas para cada casilla sin mina.
        """
        for fila in range(self.numero_filas):
            for columna in range(self.numero_columnas):
                if self.casillas[fila][columna].hay_mina:
                    continue

                contador = 0
                for fila_vecina, columna_vecina in self._obtener_vecinos(fila, columna):
                    if self.casillas[fila_vecina][columna_vecina].hay_mina:
                        contador += 1

                self.casillas[fila][columna].minas_vecinas = contador

    def _verificar_victoria(self) -> bool:
        """
        Metodo que verifica si todas las casillas sin mina ya fueron descubiertas.
        """
        for fila in range(self.numero_filas):
            for columna in range(self.numero_columnas):
                casilla = self.casillas[fila][columna]
                if not casilla.hay_mina and not casilla.descubierta:
                    return False
        return True

    def cambiar_bandera(self, fila: int, columna: int):
        """
        Metodo que alterna el estado de bandera de una casilla oculta y notifica a los observadores.
        """
        if not (0 <= fila < self.numero_filas and 0 <= columna < self.numero_columnas):
            raise IndexError("La casilla esta fuera del rango del tablero")

        if self.fin_juego:
            return

        casilla = self.casillas[fila][columna]
        if casilla.descubierta:
            return

        casilla.cambiar_bandera()

        evento = {
            "casillas_modificadas": [(fila, columna)],
            "fin_juego": self.fin_juego,
            "victoria": self.victoria,
            "mina_explotada": None,
        }
        self.notificar_observadores(evento)

    def descubrir(self, fila: int, columna: int):
        """
        Metodo que descubre una casilla, expande en cascada si tiene 0 minas vecinas y actualiza el estado del juego.
        """
        if not (0 <= fila < self.numero_filas and 0 <= columna < self.numero_columnas):
            raise IndexError("La casilla esta fuera del rango del tablero")

        if self.fin_juego:
            return

        casilla_inicial = self.casillas[fila][columna]
        if casilla_inicial.descubierta or casilla_inicial.tiene_bandera:
            return

        modificadas = []
        explotada = None

        # Caso 1: El jugador descubre una mina (Derrota)
        if casilla_inicial.hay_mina:
            casilla_inicial.descubierta = True
            self.fin_juego = True
            self.victoria = False
            explotada = (fila, columna)
            modificadas.append((fila, columna))

            # Revelar el resto de las minas del tablero al perder
            for f in range(self.numero_filas):
                for c in range(self.numero_columnas):
                    if self.casillas[f][c].hay_mina and (f, c) != (fila, columna):
                        self.casillas[f][c].descubierta = True
                        modificadas.append((f, c))
        else:
            # Caso 2: Casilla segura (Expansion iterativa en cascada si minas_vecinas == 0)
            cola = [(fila, columna)]
            visitadas = {(fila, columna)}

            while cola:
                f_actual, c_actual = cola.pop(0)
                casilla_actual = self.casillas[f_actual][c_actual]

                if casilla_actual.tiene_bandera:
                    continue

                if not casilla_actual.descubierta:
                    casilla_actual.descubierta = True
                    modificadas.append((f_actual, c_actual))

                if casilla_actual.minas_vecinas == 0:
                    for f_vec, c_vec in self._obtener_vecinos(f_actual, c_actual):
                        if (f_vec, c_vec) not in visitadas:
                            vecina = self.casillas[f_vec][c_vec]
                            if not vecina.hay_mina and not vecina.descubierta and not vecina.tiene_bandera:
                                visitadas.add((f_vec, c_vec))
                                cola.append((f_vec, c_vec))

            # Verificar si con esta jugada se ganaron todas las casillas seguras
            if self._verificar_victoria():
                self.fin_juego = True
                self.victoria = True

        evento = {
            "casillas_modificadas": modificadas,
            "fin_juego": self.fin_juego,
            "victoria": self.victoria,
            "mina_explotada": explotada,
        }
        self.notificar_observadores(evento)




     