class Casilla:
    """
    Clase que representa una casilla (celda) en el tablero de Buscaminas.

    Atributos:
        hay_mina (bool): Nos indica si la casilla tiene o no mina.
        descubierta (bool): Nos indica si la casilla ya fue visitada/revelada por el jugador.
        tiene_bandera (bool): Nos indica si el jugador marcó la casilla como sospechosa de mina.
        minas_vecinas (int): Nos indica el número de minas que hay en las 8 casillas adyacentes.
    """

    def __init__(self):
        """Constructor que se encarga de inicializar una nueva casilla cubierta, sin mina y sin bandera."""
        self.hay_mina = False
        self.descubierta = False
        self.tiene_bandera = False
        self.minas_vecinas = 0

    def cambiar_bandera(self):
        """
        Se encarga de poner o quitar una bandera sobre una casilla.
        Entra en operación solo si la casilla sigue cubierta (oculta).
        """
        if not self.descubierta:
            self.tiene_bandera = not self.tiene_banderaß



    