from abc import ABC, abstractmethod 

class Observador(ABC):
    "No se documentar aqui xd, pero esta es una interfaz que debe de implementar VISTA."
    "Acuerdate serchez de hacer esta porqueria, recibe un dict y no regresa nada."
    @abstractmethod
    def acrualizar(self, evento:dict) -> None:
        pass

class Sujeto:
    "Hereda de modelo y es la que notifica de cambios."
    "Metodos de control para las listas de obs"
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
    