import unittest
from unittest.mock import patch
from Controlador.factory import TableroFact


class TestTableroFact(unittest.TestCase):
    """Clase de pruebas para verificar la creacion de tableros segun la dificultad."""

    @patch("Controlador.factory.tablero")
    def test_niveles_clasicos(self, tablero_mock):
        """Verifica que cada nivel clasico cree el tablero con sus dimensiones y minas exactas."""
        esperado = {"Fácil": (9, 9, 10), "Medio": (16, 16, 40), "Difícil": (16, 30, 99)}
        for nivel, args in esperado.items():
            TableroFact.crear_tablero(nivel)
            tablero_mock.assert_called_with(*args)

    @patch("Controlador.factory.tablero")
    def test_devuelve_instancia_del_tablero(self, tablero_mock):
        """Verifica que crear_tablero devuelva la instancia generada por tablero."""
        self.assertIs(TableroFact.crear_tablero("Fácil"), tablero_mock.return_value)

    def test_nivel_invalido(self):
        """Verifica que se lance ValueError cuando se solicita una dificultad inexistente."""
        with self.assertRaises(ValueError):
            TableroFact.crear_tablero("Imposible")


if __name__ == "__main__":
    unittest.main()