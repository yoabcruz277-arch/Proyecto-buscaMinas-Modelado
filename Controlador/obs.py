from abc import ABC, abstractmethod

class Observador(ABC):
    """Interfaz que debe implementar la Vista para recibir notificaciones del Modelo."""

    @abstractmethod
    def actualizar(self, evento: dict) -> None:
        pass

class Sujeto:
    """Clase base de la que hereda el Modelo para notificar cambios a sus observadores."""

    def __init__(self):
        self._observadores: list[Observador] = []

    def agregar_observador(self, observador: Observador) -> None:
        if observador not in self._observadores:
            self._observadores.append(observador)

    def eliminar_observador(self, observador: Observador) -> None:
        if observador in self._observadores:
            self._observadores.remove(observador)

    def notificar_observadores(self, evento: dict) -> None:
        for observador in self._observadores:
            observador.actualizar(evento)
    