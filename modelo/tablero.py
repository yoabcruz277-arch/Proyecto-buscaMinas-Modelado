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
        fin_juego (bool): Indica si la partida ya termin0
        victoria (bool): Indica si el jugador gano la partida.
        casillas (list[list[Casilla]]): Matriz bidimensional de objetos Casilla.
    """
    def __init__(self,filas , columnas,minas):
        super().__init__()
        if not (filas > 0 and columnas > 0 and 0 < minas < filas * columnas):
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

    def _obtener_vecinos(self,fila,columna ):
        """
        Metodo que devuleve  una lista con las coordenadas (fila, columna) válidas de las casillas vecinas
        """
        if not (0 <= fila < self.numero_filas and 0 <= columna < self.numero_columnas):
            raise IndexError("LA casilla esta fuera del rango del tablero")
        vecinos=[]
        for desplazamiento_fila in [-1, 0, 1]:
            for desplazamiento_columna in [-1, 0, 1]:
                if desplazamiento_fila == 0 and desplazamiento_columna == 0:
                    continue

                fila_vecina = fila + desplazamiento_fila
                columna_vecina = columna + desplazamiento_columna

                if 0 <= fila_vecina < self.numero_filas and 0 <= columna_vecina < self.numero_columnas:
                    vecinos.append((fila_vecina, columna_vecina))

        return vecinos

    def colocar_minas (self,fila_segura: int =None, columna_segura: int =None, coordenadas_fijas:list[tuple[int,int]]=None): 
        if coordenadas_fijas is not None:
            if len(coordenadas_fijas) != self.numero_minas:
                raise ValueError("La cantidad de coordenadas fijas no coincide con numero_minas.")

            for fila, columna in coordenadas_fijas:
                if not (0 <= fila < self.numero_filas and 0 <= columna < self.numero_columnas):
                    raise ValueError("Una coordenada fija está fuera de los límites del tablero.")
                self.casillas[fila][columna].tiene_mina = True
        else:
            coordenadas_disponibles = []
            for fila in range(self.numero_filas):
                for columna in range(self.numero_columnas):
                    if (fila, columna) != (fila_segura, columna_segura):
                        coordenadas_disponibles.append((fila, columna))

            minas_elegidas = random.sample(coordenadas_disponibles, self.numero_minas)
            for fila, columna in minas_elegidas:
                self.casillas[fila][columna].tiene_mina = True

        self._contar_minas_vecinas()

    def _contar_minas_vecinas(self) :
        """Calcula y asigna el número de minas vecinas para cada casilla sin mina."""
        for fila in range(self.numero_filas):
            for columna in range(self.numero_columnas):
                if self.casillas[fila][columna].tiene_mina:
                    continue

                contador = 0
                for fila_vecina, columna_vecina in self._obtener_vecinos(fila, columna):
                    if self.casillas[fila_vecina][columna_vecina].tiene_mina:
                        contador += 1

                self.casillas[fila][columna].minas_vecinas = contador

    def cambiar_bandera(self,fila:int,columna:int):
        
        
        
        
        
        # ESTO TIENE QUE IR AL FINAL DEL METODO.
        
        evento = {
            "casillas_modificadas": [(fila, columna)],
            "fin_juego": self.fin_juego,
            "victoria": self.victoria,
            "mina_explotada": None,
        }
        self.notificar_observadores(evento)
    
    def descubrir(self,fila:int,columna:int):




        # ESTO TIENE QUE IR AL FINAL DEL METODO.
        
        evento = {
            "casillas_modificadas": modificadas,
            "fin_juego": self.fin_juego,
            "victoria": self.victoria,
            "mina_explotada": explotada,
        }
        self.notificar_observadores(evento)




    