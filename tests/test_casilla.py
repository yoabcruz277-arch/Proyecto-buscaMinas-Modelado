import unittest

from modelo.casilla import Casilla


class TestCasilla(unittest.TestCase):
    def test_estado_inicial(self):
        c = Casilla()
        self.assertFalse(c.hay_mina)
        self.assertFalse(c.descubierta)
        self.assertFalse(c.tiene_bandera)
        self.assertEqual(c.minas_vecinas, 0)

    def test_cambiar_bandera_alterna(self):
        c = Casilla()
        c.cambiar_bandera()
        self.assertTrue(c.tiene_bandera)
        c.cambiar_bandera()
        self.assertFalse(c.tiene_bandera)

    def test_no_se_puede_poner_bandera_en_descubierta(self):
        c = Casilla()
        c.descubierta = True
        c.cambiar_bandera()
        self.assertFalse(c.tiene_bandera)


if __name__ == "__main__":
    unittest.main()