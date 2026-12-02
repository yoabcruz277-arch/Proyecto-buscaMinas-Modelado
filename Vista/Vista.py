"""
voy a hacer comentarios propios para que ustedes
tmb entiendan qlq, ahi le cambian.
Para que funcione el doc o lo que sea
"""


#Biblioteca que es para hacer la interfaz
import tkinter as ventana
#Para el sistema operativo
import os 
#Para enumeraciones bonitas
from enum import Enum
#Para usar widgets (botones y asi) en la interfaz
from tkinter import ttk

#Por si no tiene instalado el pillow, tire el except y 
#se pueda seguir ejecutando sin que estalle
try:
    """Para abrir, moverle a imagenes del tkinter"""
    from PIL import Image, ImageTk
    DESCARGO_PILLOW=True
except ImportError:
    DESCARGO_PILLOW=False

#Respaldos con emojis para el trycatch vea el false
bandera_respaldo="🚩"
bomba_respaldo="💣"

#El tamaño fijo del cuadro (36 px) y el tamaño exacto de todos
#los iconos (30 px) evitan que la pantalla vibre o se mueva al descubrir casillas
PIXELES_CUADRO=36
PIXELES_CARA=34
PIXELES_ICONO=30

#Diccionario que asocia cada número del 1 al 8 con su color en negritas
COLORES_NUMERO = {
    1: "#0044FF", 
    2: "#008A00", 
    3: "#E60000",  
    4: "#4B0082",  
    5: "#8B0000",  
    6: "#008B8B",  
    7: "#111111",  
    8: "#555555",
}

#Diccionario tipo HashMap, cada nivel guarda su propia 
#paleta de colores en hexadecimal (#RRGGBB vaya)
TEMAS_NIVEL = {
    "Fácil":{
        "fondo_ventana": "#D6EAF8",       # Azul claro (easy/facil, cara sonriente)
        "fondo_panel": "#AED6F1",
        "texto_panel": "#1B4F72",
        "color_tiempo": "#0B5345",
        "casilla_cubierta": "#5DADE2",
        "casilla_descubierta": "#EBF5FB",
        "borde_tablero": "#2E86C1",
        "icono_nivel": "easy",
    },
    "Medio":{
        "fondo_ventana": "#FADBD8",       # Rojo claro (Hard/medio, cara enojada)
        "fondo_panel": "#F5B7B1",
        "texto_panel": "#78281F",
        "color_tiempo": "#922B21",
        "casilla_cubierta": "#EC7063",
        "casilla_descubierta": "#FDEDEC",
        "borde_tablero": "#CB4335",
        "icono_nivel": "hard",
    },
    "Difícil":{
        "fondo_ventana": "#641E16",       # Rojo oscuro intenso (Demon/dificil, cara endemoniada)
        "fondo_panel": "#922B21",
        "texto_panel": "#FFFFFF",
        "color_tiempo": "#F9E79F",
        "casilla_cubierta": "#C0392B",
        "casilla_descubierta": "#F9EBEA",
        "borde_tablero": "#E74C3C",
        "icono_nivel": "demon",
    },
}

COLOR_MINA_EXPLOTADA = "#FF3B30"

#Son tuplas (son como listas osea una edd, pero no modificables) con formatos
#que hace que el tkinter configure textos
FUENTE_CASILLA=("Arial",13,"bold")   #(tipografía,tamaño,estilo)
FUENTE_ALERTA=("Arial",11,"bold")
FUENTE_TITULOS=("Arial",11,"bold")
FUENTE_RELOJ=("Arial",12,"bold")

#Clase que hereda de Enum. Define el vocabulario 
#entre vista y el controlador
class EstadoVisual(Enum):
    """
    Las 6 apariencias que puede tener una casilla en la ventana.
    Los números 1 al 6 son solo identificadores internos únicos para cada constante
    """
    CUBIERTA=1         #sin abrir
    BANDERA=2          #con bandera
    VACIA=3            #descubierta, sin número
    NUMERO=4           #descubierta, con número del 1 al 8
    MINA=5             #mina revelada al perder
    MINA_EXPLOTADA=6   #la mina específica que el jugador pisó

class GestorImagenes:
    """
    Constructor de imágenes (.png o .jpg) desde la carpeta del programa o 'imagenes'
    y las redimensiona al tamaño para evitar movimientos en la interfaz (como bugs visuales)
    """
    def __init__(self):
        #Diccionario vacío donde guardaremos las imágenes cargadas. Para
        #no ser borrado y no sea un cuadro blanco
        self._cache={}
        #Base transparente de 30x30 px, hace que todas las casillas midan
        #lo mismo tengan imagen o no.
        self.transparente=ventana.PhotoImage(width=PIXELES_ICONO, height=PIXELES_ICONO)

        #Llama al método auxiliar _cargar para buscar cada imagen 
        #y dejarla lista para usarse
        self.bandera=self._cargar("bandera",PIXELES_ICONO,PIXELES_ICONO)
        self.tnt=self._cargar("tnt",PIXELES_ICONO,PIXELES_ICONO)
        self.caras_nivel={
                    "easy": self._cargar("easy",PIXELES_CARA,PIXELES_CARA),
                    "hard": self._cargar("hard",PIXELES_CARA,PIXELES_CARA),
                    "demon": self._cargar("demon",PIXELES_CARA,PIXELES_CARA),
                }

    def _cargar(self,nombre,ancho,alto):
        
        if not DESCARGO_PILLOW:
            return None

        carpeta_actual=os.path.dirname(os.path.abspath(__file__))  #El __file__ es la ruta de este archivo
        #Arma una lista probando .png tanto dentro de una carpeta imagenes como sueltos en la carpeta principal
        rutas_posibles=[
            os.path.join(carpeta_actual, "imagenes", f"{nombre}.png"), #La f sirve para insertar variables o expresiones dentro de un texto usando llaves
            os.path.join(carpeta_actual, f"{nombre}.png"),
        ]

        for ruta in rutas_posibles:
            if os.path.exists(ruta): #verifica cuál de las rutas posibles existe
                try:
                    img=Image.open(ruta).convert("RGBA") #Abre la foto y asegura soporte de transparencia (RGBA)
                    img=img.resize((ancho, alto), Image.Resampling.LANCZOS) #Reescala la imagen al tamaño exacto usando un filtro (LANCZOS) para que el pixel-art no se deforme feo
                    foto=ImageTk.PhotoImage(img) #Convierte la imagen de Pillow a un objeto compatible con tkinter
                    self._cache[nombre]=foto #Guarda la imagen en _cache y la devuelve
                    return foto
                except Exception as error:
                    print(f"No se pudo cargar {ruta}: {error}")

        return None #Si no encontró ningún archivo, devuelve None

class Temporizador:
    """Cuenta segundos usando el reloj interno de tkinter (after)"""
    def __init__(self,ventana_prinicipal,actualizar):
            self._ventana_prinicipal = ventana_prinicipal
            self._actualizar=actualizar
            self._segundos=0
            self._identificador=None #Guarda el identificador de la alarma. Si vale None, es pq el reloj está apagado

    def iniciar(self):
        """Inicia el contador si aún no estaba contando"""
        if self._identificador is None:   #Revisa si es None, para no encender dos relojes al mismo tiempo
            self._identificador=self._ventana_prinicipal.after(1000, self._pasar_segundo)  #"Dentro de 1000 milisegundos, ejecuta _pasar_segundo sin congelar la ventana"

    def detener(self):
        """Detiene el reloj en el segundo actual"""
        if self._identificador is not None:
            self._ventana_prinicipal.after_cancel(self._identificador) #Para cancelar el siguiente ciclo pendiente y pone el identificador en None
            self._identificador=None

    def reiniciar(self):
        """Detiene el reloj y lo regresa a 0"""
        self.detener()
        self._segundos=0
        self._actualizar(0)

    def segundos_pasados(self):
        return self._segundos

    def _pasar_segundo(self):
        self._segundos+=1 #Suma 1 para que se pinte el nuevo número en la barra superior, y se vuelve a llamar a sí mismo dentro de otro segundo
        self._actualizar(self._segundos)
        self._identificador=self._ventana_prinicipal.after(1000,self._pasar_segundo)

class CasillaVista:
    """Representa un solo cuadrito del tablero, este conoce su (fila y columna) y cómo pintarse."""

    def __init__(self, contenedor,fila,columna,al_clic_izquierdo,al_clic_derecho,imagenes,tema):
        self.fila=fila
        self.columna=columna
        self._al_clic_izquierdo=al_clic_izquierdo
        self._al_clic_derecho=al_clic_derecho
        self._imagenes=imagenes
        self._tema=tema

        # Dimensiones fijas en píxeles para que nunca brinque la interfaz
        self._etiqueta=ventana.Label(  #Label en lugar de Button porque Label respeta los colores de fondo por igual
            contenedor,
            text="",
            image=self._imagenes.transparente,  #Al asignarle una image, tkinter interpreta width=36 y height=36 en píxeles (en lugar de caracteres de texto), creando cuadrados perfectos.
            compound="center",  #Deja dibujar tanto texto (números) como imágenes centrados en el mismo cuadro.
            width=PIXELES_CUADRO,
            height=PIXELES_CUADRO,
            font=FUENTE_CASILLA,
            borderwidth=2,
        )
        self._etiqueta.grid(row=fila,column=columna,padx=1,pady=1) #Coloca el cuadro en la fila y columna exacta de la cuadrícula dejando 1 píxel de separación para que se distinga cada cuadrado entre si
        
        # Conecta los eventos del ratón sobre ese cuadro:
        self._etiqueta.bind("<Button-1>",self._clic_izquierdo) #Clic izquierdo
        self._etiqueta.bind("<Button-3>",self._clic_derecho) #Clic derecho en Windows y Linux
        self._etiqueta.bind("<Button-2>",self._clic_derecho) #Clic derecho en mac xd

        self.dibujar(EstadoVisual.CUBIERTA) #Pinta el cuadro como cerrado

    def dibujar(self, estado, numero=0):
        """Pinta la casilla según el estado recibido del Controlador."""
        color_cubierta=self._tema["casilla_cubierta"]
        color_descubierta=self._tema["casilla_descubierta"]

        if estado==EstadoVisual.CUBIERTA:
            self._pintar("",color_cubierta,"raised",imagen=self._imagenes.transparente) #El raised, le da borde 3D elevado (casilla sin abrir)

        elif estado == EstadoVisual.BANDERA: #Si hay imagen la pone y si no usa el emoji de respaldo
            if self._imagenes.bandera is not None:
                self._pintar("",color_cubierta,"raised",imagen=self._imagenes.bandera) 
            else:
                self._pintar(bandera_respaldo,color_cubierta,"raised",
                             color_texto="#D32F2F",imagen=self._imagenes.transparente)

        elif estado==EstadoVisual.VACIA:
            self._pintar("",color_descubierta,"sunken",imagen=self._imagenes.transparente) #El sunken le da borde hundido (casilla ya abierta)

        elif estado==EstadoVisual.NUMERO:
            color=COLORES_NUMERO.get(numero, "#111111")
            self._pintar(str(numero),color_descubierta,"sunken",  #El str es para convertir la variable a número
                         color_texto=color, imagen=self._imagenes.transparente)

        elif estado==EstadoVisual.MINA:
            if self._imagenes.tnt is not None:
                self._pintar("",color_descubierta,"sunken",imagen=self._imagenes.tnt)
            else:
                self._pintar(bomba_respaldo, color_descubierta, "sunken",
                             imagen=self._imagenes.transparente)

        elif estado==EstadoVisual.MINA_EXPLOTADA:
            if self._imagenes.tnt is not None:
                self._pintar("",COLOR_MINA_EXPLOTADA,"sunken",imagen=self._imagenes.tnt)
            else:
                self._pintar(bomba_respaldo,COLOR_MINA_EXPLOTADA, "sunken",
                             imagen=self._imagenes.transparente)

    def _pintar(self, texto, fondo, relieve, color_texto="black", imagen=None):
        """
        Similar a dibujar, evalúa qué EstadoVisual llegó y actualiza
        las propiedades visuales del Label
        """
        self._etiqueta.config(
            text=texto,
            bg=fondo,
            relief=relieve,
            fg=color_texto,
            image=imagen if imagen is not None else self._imagenes.transparente,
        )

    def _clic_izquierdo(self, evento):
        """
        Cuando tkinter dispara un .bind(), envía un objeto evento con datos del ratón
        que lo recibimos y  llamamos a la función de VistaBuscaminas pasándole nuestra 
        self.fila y self.columna
        """
        self._al_clic_izquierdo(self.fila, self.columna)

    def _clic_derecho(self, evento):
        self._al_clic_derecho(self.fila, self.columna)



    




