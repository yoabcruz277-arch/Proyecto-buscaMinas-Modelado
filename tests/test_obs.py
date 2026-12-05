import unittest

from Controlador.obs import Observador, Sujeto


class ObservadorFalso(Observador):
    def __init__(self):
        self.eventos = []

    def actualizar(self, evento: dict) -> None:
        self.eventos.append(evento)


class TestSujeto(unittest.TestCase):
    def setUp(self):
        self.sujeto = Sujeto()
        self.obs = ObservadorFalso()

    def test_notifica_a_observadores(self):
        self.sujeto.agregar_observador(self.obs)
        self.sujeto.notificar_observadores({"tipo": "x"})
        self.assertEqual(self.obs.eventos, [{"tipo": "x"}])

    def test_no_duplica_observadores(self):
        self.sujeto.agregar_observador(self.obs)
        self.sujeto.agregar_observador(self.obs)
        self.sujeto.notificar_observadores({"tipo": "x"})
        self.assertEqual(len(self.obs.eventos), 1)

    def test_eliminar_observador(self):
        self.sujeto.agregar_observador(self.obs)
        self.sujeto.eliminar_observador(self.obs)
        self.sujeto.notificar_observadores({"tipo": "x"})