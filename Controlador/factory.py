from modelo.tablero import tablero

class TableroFact:
    """Esta es la factory que se encarga de crear los tableros segun la dificultad"""

    CONFIGURACIONES = {
        "Fácil": (9, 9, 10),
        "Medio": (16, 16, 40),
        "Difícil": (16, 30, 99),
    }

    @classmethod
    def crea_tablero(cls, nivel: str) -> tablero:
        "Aqui es donde se verifica el nivel ingresado y se crea"
        
        if nivel not in cls.CONFIGURACIONES:
            raise ValueError(f"Ingersa una dificultad valida: {nivel}")
        
        filas, columnas, minas = cls.CONFIGURACIONES[nivel]
        nuevo_tablero = tablero(filas, columnas, minas)
        
        return nuevo_tablero