"""
Entrada principal del juego.
Aquí esto esta uniendo el MVC en un main, para poder abrirlo desde la raíz.
"""
from Controlador.controlador import ControladorBuscaminas
from Controlador.factory import TableroFact
from Vista.Vista import Vista

def main():
    """Instancia los componentes del MVC"""
    #Los nombres de los niveles salen de la Factory, de menor a mayor dificultad
    niveles=list(TableroFact.CONFIGURACIONES.keys())
    #Creamos la interfaz (Vista)
    vista=Vista(niveles)
    #Creamos el Controlador
    controlador=ControladorBuscaminas(vista)
    #Enlazamos la Vista con su Controlador y empezamos el bucle
    vista.set_controlador(controlador)   #La Vista necesita saber a quién avisar
    vista.start()


if __name__=="__main__":
    main()