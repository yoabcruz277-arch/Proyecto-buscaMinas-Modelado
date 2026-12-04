from modelo.tablero import tablero

class TableroFact:
    """Factory encargada de construir instancias de tablero según la dificultad."""

    CONFIGURACIONES = {
        "Fácil": (9, 9, 10),
        "Medio": (16, 16, 40),
        "Difícil": (16, 30, 99),
    }

    @classmethod
    def crear_tablero(cls, nivel: str) -> tablero:
        """Verifica que el nivel exista y devuelve un tablero configurado."""
        if nivel not in cls.CONFIGURACIONES:
            raise ValueError(f"Ingresa una dificultad válida: {nivel}")

        filas, columnas, minas = cls.CONFIGURACIONES[nivel]
        return tablero(filas, columnas, minas)