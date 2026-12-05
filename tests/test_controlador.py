import unittest
from unittest.mock import MagicMock

from Controlador.controlador import ControladorBuscaminas


def crear_modelo_falso():
    return MagicMock(numero_filas=9, numero_columnas=9, fin_juego=False)


class TestControlador(unittest.TestCase):
    def setUp(self):
        self.vista = MagicMock()
        self.modelo = crear_modelo_falso()
        self.fabrica = MagicMock()
        self.fabrica.crear_tablero.return_value = self.modelo
        self.ctrl = ControladorBuscaminas(self.vista, self.fabrica)

    def test_new_game_conecta_vista_y_modelo(self):
        self.ctrl.new_game()
        self.fabrica.crear_tablero.assert_called_once_with("Fácil")
        self.modelo.agregar_observador.assert_called_once_with(self.vista)
        self.vista.set_modelo.assert_called_once_with(self.modelo)
        self.vista.construir_tablero.assert_called_once_with(9, 9)

    def test_new_game_cambia_nivel(self):
        self.ctrl.new_game("Medio")
        self.fabrica.crear_tablero.assert_called_once_with("Medio")
        self.assertEqual(self.ctrl.nivel_actual, "Medio")

    def test_new_game_reutiliza_nivel_actual(self):
        self.ctrl.new_game("Difícil")
        self.ctrl.new_game()
        self.assertEqual(self.fabrica.crear_tablero.call_args[0][0], "Difícil")

    def test_new_game_desuscribe_modelo_anterior(self):
        self.ctrl.new_game()
        anterior = self.modelo
        self.fabrica.crear_tablero.return_value = crear_modelo_falso()
        self.ctrl.new_game()
        anterior.eliminar_observador.assert_called_once_with(self.vista)

    def test_new_game_reinicia_estado(self):
        self.ctrl.new_game()
        self.ctrl.descubrir_casilla(0, 0)
        self.ctrl.juego_terminado = True
        self.ctrl.new_game()
        self.assertFalse(self.ctrl.partida_iniciada)
        self.assertFalse(self.ctrl.juego_terminado)

    def test_primer_descubrir_coloca_minas_con_casilla_segura(self):
        self.ctrl.new_game()
        self.ctrl.descubrir_casilla(1, 2)
        self.modelo.colocar_minas.assert_called_once_with(fila_segura=1, columna_segura=2)
        self.modelo.descubrir.assert_called_once_with(1, 2)

    def test_minas_se_colocan_una_sola_vez(self):
        self.ctrl.new_game()
        self.ctrl.descubrir_casilla(0, 0)
        self.ctrl.descubrir_casilla(1, 1)
        self.assertEqual(self.modelo.colocar_minas.call_count, 1)
        self.assertEqual(self.modelo.descubrir.call_count, 2)

    def test_bandera_no_coloca_minas(self):
        self.ctrl.new_game()
        self.ctrl.alternar_bandera(3, 3)
        self.modelo.cambiar_bandera.assert_called_once_with(3, 3)
        self.modelo.colocar_minas.assert_not_called()

    def test_bandera_antes_de_descubrir_mantiene_primer_clic_seguro(self):
        self.ctrl.new_game()
        self.ctrl.alternar_bandera(3, 3)
        self.ctrl.descubrir_casilla(0, 0)
        self.modelo.colocar_minas.assert_called_once_with(fila_segura=0, columna_segura=0)

    def test_fin_de_juego_bloquea_acciones(self):
        self.ctrl.new_game()
        self.modelo.fin_juego = True
        self.ctrl.descubrir_casilla(0, 0)
        self.assertTrue(self.ctrl.juego_terminado)

        self.ctrl.descubrir_casilla(1, 1)
        self.ctrl.alternar_bandera(2, 2)
        self.assertEqual(self.modelo.descubrir.call_count, 1)
        self.modelo.cambiar_bandera.assert_not_called()

    def test_sin_modelo_no_hace_nada(self):
        self.ctrl.descubrir_casilla(0, 0)
        self.ctrl.alternar_bandera(0, 0)
        self.modelo.descubrir.assert_not_called()


if __name__ == "__main__":
    unittest.main()