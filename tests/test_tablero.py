import unittest
from unittest.mock import MagicMock
from modelo.casilla import Casilla
from modelo.tablero import tablero as Tablero


def tablero_fijo(filas, columnas, minas):
    """Funcion auxiliar que crea un tablero con minas en coordenadas fijas."""
    t = Tablero(filas, columnas, len(minas))
    t.colocar_minas(coordenadas_fijas=minas)
    return t


class TestConstruccion(unittest.TestCase):
    """Clase de pruebas para verificar la creacion y estado inicial del tablero."""

    def test_dimensiones_invalidas(self):
        """Verifica que se lance ValueError cuando las dimensiones o minas son invalidas."""
        for args in [(0, 5, 1), (5, 0, 1), (3, 3, 0), (3, 3, 9), (3, 3, 10)]:
            with self.subTest(args=args):
                with self.assertRaises(ValueError):
                    Tablero(*args)

    def test_estado_inicial(self):
        """Verifica que el tablero inicie con todas las casillas cubiertas y sin minas."""
        t = Tablero(4, 5, 3)
        self.assertEqual((t.numero_filas, t.numero_columnas, t.numero_minas), (4, 5, 3))
        self.assertFalse(t.fin_juego)
        self.assertFalse(t.victoria)
        self.assertEqual(len(t.casillas), 4)
        self.assertTrue(all(len(f) == 5 for f in t.casillas))
        self.assertTrue(all(not c.descubierta and not c.hay_mina
                            for f in t.casillas for c in f))


class TestVecinos(unittest.TestCase):
    """Clase de pruebas para verificar el calculo de casillas vecinas."""

    def setUp(self):
        """Inicializa un tablero de 5x5 antes de cada prueba."""
        self.t = Tablero(5, 5, 3)

    def test_centro_orilla_esquina(self):
        """Verifica la cantidad correcta de vecinos en centro, bordes y esquinas."""
        self.assertEqual(len(self.t._obtener_vecinos(2, 2)), 8)
        self.assertEqual(len(self.t._obtener_vecinos(0, 2)), 5)
        self.assertEqual(len(self.t._obtener_vecinos(0, 0)), 3)
        self.assertEqual(len(self.t._obtener_vecinos(4, 4)), 3)

    def test_fuera_de_rango(self):
        """Verifica que se lance IndexError al pedir vecinos fuera del tablero."""
        with self.assertRaises(IndexError):
            self.t._obtener_vecinos(5, 0)
        with self.assertRaises(IndexError):
            self.t._obtener_vecinos(-1, 0)


class TestColocarMinas(unittest.TestCase):
    """Clase de pruebas para verificar la colocacion de minas y conteo de vecinas."""

    def test_cantidad_aleatoria(self):
        """Verifica que se coloque el numero exacto de minas aleatorias."""
        t = Tablero(9, 9, 10)
        t.colocar_minas()
        total = sum(c.hay_mina for f in t.casillas for c in f)
        self.assertEqual(total, 10)

    def test_casilla_segura_nunca_tiene_mina(self):
        """Verifica que la casilla del primer clic nunca tenga una mina."""
        for _ in range(100):
            t = Tablero(3, 3, 8)   # 8 minas en 9 casillas: solo la segura queda libre
            t.colocar_minas(fila_segura=1, columna_segura=1)
            self.assertFalse(t.casillas[1][1].hay_mina)
            self.assertEqual(sum(c.hay_mina for f in t.casillas for c in f), 8)

    def test_coordenadas_fijas(self):
        """Verifica que las minas se coloquen exactamente en las coordenadas fijas."""
        t = tablero_fijo(4, 4, [(0, 0), (3, 3)])
        self.assertTrue(t.casillas[0][0].hay_mina)
        self.assertTrue(t.casillas[3][3].hay_mina)
        self.assertEqual(sum(c.hay_mina for f in t.casillas for c in f), 2)

    def test_coordenadas_fijas_cantidad_incorrecta(self):
        """Verifica que se lance ValueError si la lista de minas no coincide con numero_minas."""
        with self.assertRaises(ValueError):
            Tablero(4, 4, 2).colocar_minas(coordenadas_fijas=[(0, 0)])

    def test_coordenadas_fijas_fuera_de_limites(self):
        """Verifica que se lance ValueError si una coordenada fija sale del tablero."""
        with self.assertRaises(ValueError):
            Tablero(4, 4, 1).colocar_minas(coordenadas_fijas=[(4, 0)])

    def test_conteo_de_minas_vecinas(self):
        """Verifica el conteo de minas vecinas alrededor de una esquina."""
        t = tablero_fijo(4, 4, [(0, 0)])
        self.assertEqual(t.casillas[0][1].minas_vecinas, 1)
        self.assertEqual(t.casillas[1][0].minas_vecinas, 1)
        self.assertEqual(t.casillas[1][1].minas_vecinas, 1)
        self.assertEqual(t.casillas[2][2].minas_vecinas, 0)
        self.assertEqual(t.casillas[3][3].minas_vecinas, 0)

    def test_conteo_centro_rodeado(self):
        """Verifica que una mina en el centro sume 1 a sus 8 casillas vecinas."""
        t = tablero_fijo(3, 3, [(1, 1)])
        for fila in range(3):
            for col in range(3):
                if (fila, col) != (1, 1):
                    self.assertEqual(t.casillas[fila][col].minas_vecinas, 1)


class TestBanderas(unittest.TestCase):
    """Clase de pruebas para verificar la colocacion y retiro de banderas."""

    def setUp(self):
        """Inicializa un tablero y un observador simulado antes de cada prueba."""
        self.t = tablero_fijo(4, 4, [(0, 0)])
        self.obs = MagicMock()
        self.t.agregar_observador(self.obs)

    def test_alterna_bandera_y_notifica(self):
        """Verifica que poner y quitar bandera actualice la casilla y notifique."""
        self.t.cambiar_bandera(2, 2)
        self.assertTrue(self.t.casillas[2][2].tiene_bandera)
        evento = self.obs.actualizar.call_args[0][0]
        self.assertEqual(evento["casillas_modificadas"], [(2, 2)])
        self.assertFalse(evento["fin_juego"])
        self.t.cambiar_bandera(2, 2)
        self.assertFalse(self.t.casillas[2][2].tiene_bandera)

    def test_bandera_no_afecta_resultado(self):
        """Verifica que poner una bandera no termine la partida."""
        self.t.cambiar_bandera(3, 3)        # bandera en casilla sin mina
        self.assertFalse(self.t.fin_juego)

    def test_no_bandera_en_descubierta(self):
        """Verifica que no se pueda poner bandera en una casilla ya descubierta."""
        self.t.descubrir(3, 3)
        self.t.cambiar_bandera(3, 3)
        self.assertFalse(self.t.casillas[3][3].tiene_bandera)


class TestDescubrir(unittest.TestCase):
    """Clase de pruebas para verificar la apertura de casillas, cascada, victoria y derrota."""

    def setUp(self):
        """Inicializa un tablero y un observador simulado antes de cada prueba."""
        self.t = tablero_fijo(4, 4, [(0, 0)])
        self.obs = MagicMock()
        self.t.agregar_observador(self.obs)

    def _evento(self):
        """Metodo auxiliar que obtiene el ultimo diccionario de evento notificado."""
        return self.obs.actualizar.call_args[0][0]

    def test_descubrir_numero_no_se_expande(self):
        """Verifica que descubrir una casilla con numero no abra sus vecinas."""
        self.t.descubrir(1, 1)
        descubiertas = [(f, c) for f in range(4) for c in range(4)
                        if self.t.casillas[f][c].descubierta]
        self.assertEqual(descubiertas, [(1, 1)])
        self.assertFalse(self.t.fin_juego)

    def test_descubrir_mina_pierde(self):
        """Verifica que descubrir una mina termine el juego en derrota."""
        self.t.descubrir(0, 0)
        self.assertTrue(self.t.fin_juego)
        self.assertFalse(self.t.victoria)
        self.assertEqual(self._evento()["mina_explotada"], (0, 0))

    def test_derrota_reporta_todas_las_minas(self):
        """Verifica que al perder se incluyan todas las minas en casillas_modificadas."""
        t = tablero_fijo(4, 4, [(0, 0), (3, 3)])
        obs = MagicMock()
        t.agregar_observador(obs)
        t.descubrir(0, 0)
        modificadas = set(obs.actualizar.call_args[0][0]["casillas_modificadas"])
        self.assertTrue({(0, 0), (3, 3)} <= modificadas)

    def test_expansion_y_victoria(self):
        """Verifica que la cascada abra las casillas seguras y declare victoria."""
        self.t.descubrir(3, 3)
        seguras = [(f, c) for f in range(4) for c in range(4) if (f, c) != (0, 0)]
        self.assertTrue(all(self.t.casillas[f][c].descubierta for f, c in seguras))
        self.assertFalse(self.t.casillas[0][0].descubierta)
        self.assertTrue(self.t.fin_juego)
        self.assertTrue(self.t.victoria)
        self.assertEqual(set(self._evento()["casillas_modificadas"]), set(seguras))

    def test_expansion_respeta_banderas(self):
        """Verifica que la expansion en cascada no abra casillas con bandera."""
        self.t.cambiar_bandera(2, 2)
        self.t.descubrir(3, 3)
        self.assertFalse(self.t.casillas[2][2].descubierta)
        self.assertTrue(self.t.casillas[2][2].tiene_bandera)
        self.assertFalse(self.t.victoria)

    def test_no_se_descubre_casilla_con_bandera(self):
        """Verifica que no se pueda descubrir directamente una casilla con bandera."""
        self.t.cambiar_bandera(0, 0)
        self.t.descubrir(0, 0)
        self.assertFalse(self.t.casillas[0][0].descubierta)
        self.assertFalse(self.t.fin_juego)

    def test_casilla_ya_descubierta_no_cambia_nada(self):
        """Verifica que volver a descubrir una casilla abierta no altere el estado."""
        self.t.descubrir(1, 1)
        self.t.descubrir(1, 1)
        self.assertTrue(self.t.casillas[1][1].descubierta)
        self.assertFalse(self.t.fin_juego)

    def test_evento_tiene_las_llaves_que_usa_la_vista(self):
        """Verifica que el evento notificado contenga las 4 llaves esperadas por la vista."""
        self.t.descubrir(1, 1)
        self.assertEqual(
            set(self._evento()),
            {"casillas_modificadas", "fin_juego", "victoria", "mina_explotada"},
        )


if __name__ == "__main__":
    unittest.main()