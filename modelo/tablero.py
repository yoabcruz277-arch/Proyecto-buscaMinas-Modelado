import random
from modelo.casilla import Casilla 
class tablero:
    """
    Clase que representa el tablero del juego Buscaminas y controla su estado y reglas.

    Atributos:
        numero_filas (int): Cantidad de filas que tendra el tablero.
        numero_columnas (int): Cantidad de columnas que tendra el tablero.
        numero_minas (int): Numero total de minas ocultas.
        fin_juego (bool): Indica si la partida ya termin0
        victoria (bool): Indica si el jugador gano la partida.
        casillas (list[list[Casilla]]): Matriz bidimensional de objetos Casilla.
    """
    def __init__(self,filas , columnas,minas):
        if not (filas>0 and columnas>0)and(0<minas<filas*columnas):
            raise ValueError(" Las DIMENSIONES del tablero son INVALIDAS o el NUMERO de MINAS sobrepasa el total de casillas")
        self.numero_minas=minas
        self.numero_filas= filas
        self.numero_columnas= columnas
        self.fin_juego= False
        self.victoria=False
        self.casillas=[]
        for i in range(self.numero_filas):
            fila_actual=[]
            for j in range (self.numero_columnas):
                fila_actual.append(Casilla())
            self.casillas.append(fila_actual)


    