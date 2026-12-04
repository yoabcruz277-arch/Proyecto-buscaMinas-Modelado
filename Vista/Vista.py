"""
voy a hacer comentarios propios para que ustedes
tmb entiendan qlq, ahi le cambian.
Para que funcione el doc o lo que sea
"""
from Controlador.obs import Observador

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
            bg=fondo,   #Background
            relief=relieve,
            fg=color_texto,   #Foreground
            image=imagen if imagen is not None else self._imagenes.transparente,
        )

    def _clic_izquierdo(self, evento):
        """
        Cuando tkinter da un .bind(), envía un objeto evento con datos del ratón
        que lo recibimos y  llamamos a la función de VistaBuscaminas pasándole nuestra 
        self.fila y self.columna
        """
        self._al_clic_izquierdo(self.fila, self.columna)

    def _clic_derecho(self, evento):
        self._al_clic_derecho(self.fila, self.columna)

# Hereda Observador de obs en Controlador.
class Vista(Observador):
    """Ventana principal de controles, banner de estado y tablero."""
    def __init__(self,nombres_niveles):
            self._controlador=None
            self._modelo=None
            self._casillas=[] #Matriz con todos los objetos de CasillaVista
            self._bloqueado=False #Cuando se gane o se pierda se vuelve true para bloquear los clics en el tablero hasta que se inicie otra partida
            self._hubo_primera_jugada=False #Para que el reloj inicie en la primera jugada

            # Ventana estándar (movible por su barra superior y con tamaño estable)
            self._ventana_prinicipal=ventana.Tk()  #Crea la ventana principal
            self._ventana_prinicipal.title("Buscaminas")
            self._ventana_prinicipal.resizable(False,False) #Para que no se vea fea las esquinas, pero deja moverla por la pantalla
            self._ventana_prinicipal.protocol("WM_DELETE_WINDOW", self._cerrar) #Es paraa que se detenga primero el temporizador antes del tache y no haya errores 
    
            self._imagenes=GestorImagenes()
            self._tema_actual=TEMAS_NIVEL.get(nombres_niveles[0],TEMAS_NIVEL["Fácil"]) #Para el nivel fácil
    
            self._crear_panel_superior(nombres_niveles)  
            self._crear_banner_alerta() #Espacio del mensaje gano o perdio
    
            self._marco_tablero=ventana.Frame(self._ventana_prinicipal,padx=6,pady=6) #tamaño
            self._marco_tablero.pack(padx=12,pady=(4,12)) #Para que queden en orden vertical (arriba hacia abajo) 
    
            self._temporizador=Temporizador(self._ventana_prinicipal, self._mostrar_tiempo) #para todo lo del temporizador
            self._aplicar_tema_ventana(nombres_niveles[0]) #Depende del nivel

    #Para el Controlador!!!! 
    def set_controlador(self, controlador):
        """Referencia al Controlador"""
        self._controlador=controlador 

    def set_modelo(self, modelo):
        """Referencia de solo lectura para consultar el estado de las casillas al pintar."""
        self._modelo = modelo

    def start(self):
        """Pide el primer tablero y hace el loop de la ventana"""
        self._nueva_partida()
        self._ventana_prinicipal.mainloop()  #lo del tkinter clásico

    def actualizar(self, evento: dict) -> None:
        if self._modelo is None:
            return

        mina_explotada = evento.get("mina_explotada")

        for fila, col in evento["casillas_modificadas"]:
            casilla = self._modelo.casillas[fila][col]

            if (fila, col) == mina_explotada:
                self.dibujar_casilla(fila, col, EstadoVisual.MINA_EXPLOTADA)
            elif casilla.tiene_mina and evento["fin_juego"] and not evento["victoria"]:
                self.dibujar_casilla(fila, col, EstadoVisual.MINA)
            elif not casilla.descubierta:
                if casilla.tiene_bandera:
                    self.dibujar_casilla(fila, col, EstadoVisual.BANDERA)
                else:
                    self.dibujar_casilla(fila, col, EstadoVisual.CUBIERTA)
            else:
                if casilla.minas_vecinas == 0:
                    self.dibujar_casilla(fila, col, EstadoVisual.VACIA)
                else:
                    self.dibujar_casilla(fila, col, EstadoVisual.NUMERO, casilla.minas_vecinas)

        if evento["fin_juego"]:
            if evento["victoria"]:
                self.mostrar_victoria()
            else:
                self.mostrar_derrota()
                
    def construir_tablero(self, filas, columnas):
        """Limpia el anterior tablero y hace nuevas casillas"""
        for widget in self._marco_tablero.winfo_children(): #Recorre los cuadros de la anterior partida
            widget.destroy() #Los destruye
        self._casillas=[] #
        for fila in range(filas): #En estos dos ciclos, crea cada casilla y la mete a casillas de la fila
            casillas_de_fila=[]
            for columna in range(columnas):
                casilla=CasillaVista(
                    self._marco_tablero, fila, columna, self._clic_izquierdo, self._clic_derecho, self._imagenes, self._tema_actual
                )
                casillas_de_fila.append(casilla) #La agrega
            self._casillas.append(casillas_de_fila) #Al terminar la fila la agrega a casillas
        self._temporizador.reiniciar()
        self._hubo_primera_jugada=False
        self._bloqueado=False
        self._limpiar_banner_alerta()

    def dibujar_casilla(self,fila,columna,estado,numero=0):
        """Actualiza una casilla específica."""
        self._casillas[fila][columna].dibujar(estado,numero) #Busca el bojeto y se repinta

    def mostrar_victoria(self):
        segundos=self._temporizador.segundos_pasados()
        self._terminar_partida(
            f"GANASTE 🗣️🔥 en {segundos}s",
            fondo_alerta="#1E8449", #Texto verde
        )

    def mostrar_derrota(self):
        segundos=self._temporizador.segundos_pasados()
        self._terminar_partida(
            f"PERDISTE 😹😹 explotó una mina en {segundos}s. Picale a 'Nueva partida'",
            fondo_alerta="#B71C1C",  #Texto rojo
        )

    def _crear_panel_superior(self, nombres_niveles):
        """Construcción interfaz panel"""
        self._panel_superior = ventana.Frame(self._ventana_prinicipal,padx=10,pady=8) #Contenedor horizontal para los controles
        self._panel_superior.pack(side="top",fill="x",padx=12,pady=(10, 0)) #El fill hace que se estire a todo lo ancho la ventana
        self._etiqueta_nivel=ventana.Label(
            self._panel_superior,text="NIVEL:",font=FUENTE_TITULOS
        )
        self._etiqueta_nivel.pack(side="left",padx=(0, 5))
        self._variable_nivel=ventana.StringVar(value=nombres_niveles[0]) #Tiene el texto seleccionado acutal de fácil,medio o difícil
        selector=ttk.Combobox( #Menu desplegable para elegir nivel (despliega las opciones)
            self._panel_superior, #Contenedor del selector
            textvariable=self._variable_nivel, #Lo contecta al nivel (que se eligió) guardandolo 
            values=list(nombres_niveles), #Lista de opciones
            state="readonly",  #Hace que no se pueda escribir, por ende solo elegir opciones
            width=9, 
            font=FUENTE_TITULOS,
        )
        selector.pack(side="left",padx=4)  #Hace visible el menu 
        selector.bind("<<ComboboxSelected>>",self._al_elegir_nivel) #Conecta a un evento, con el clic que selecciono el nivel

        #La cara de Geometry Dash al lado del selector de dificultad
        self._etiqueta_cara_nivel=ventana.Label(self._panel_superior)
        self._etiqueta_cara_nivel.pack(side="left", padx=(4, 10))

        boton_nueva=ventana.Button( #Boton de nueva partida 
            self._panel_superior,
            text="Nueva partida",
            font=FUENTE_TITULOS,
            bg="#FFFFFF",
            fg="#111111",
            relief="raised",
            padx=8,
            command=self._nueva_partida,
        )
        boton_nueva.pack(side="left", padx=5) #Se acomode de izquierda a derecha de que nivel,menú,cara,nueva partida

        # Botón rojo de cierre (✕)
        boton_cerrar=ventana.Button(
            self._panel_superior,
            text="✕",
            font=("Arial",11,"bold"),
            bg="#D32F2F",
            fg="#FFFFFF",
            activebackground="#B71C1C",
            activeforeground="#FFFFFF",
            width=3,
            relief="raised",
            command=self._cerrar,
        )
        boton_cerrar.pack(side="right",padx=(10, 0)) #Para que el tache este en la esquina derecha

        self._etiqueta_tiempo=ventana.Label( #El reloj
            self._panel_superior, text="Tiempo: 0 s", font=FUENTE_RELOJ
        )
        self._etiqueta_tiempo.pack(side="right",padx=8)

    def _crear_banner_alerta(self):
        """Crea el espacio donde estara el mensaje de cuando se gane o se pierda"""
        self._etiqueta_mensaje=ventana.Label(
            self._ventana_prinicipal, text="",height=1,font=FUENTE_ALERTA,pady=4  #El height=1 reserva el espacio vertical de un texto
        )
        self._etiqueta_mensaje.pack(fill="x", padx=12, pady=(6,2))

    def _aplicar_tema_ventana(self, nombre_nivel):
            """
            Lee el diccionario de colores del nivel elegido, repinta el fondo de la ventana,
            el panel superior, el borde del tablero y actualiza la cara del Geometry Dash al lado del selector.
            Cambia los colores de fondo y la cara según la dificultad elegida
            """
            self._tema_actual=TEMAS_NIVEL.get(nombre_nivel,TEMAS_NIVEL["Fácil"])
    
            fondo_v=self._tema_actual["fondo_ventana"]
            fondo_p=self._tema_actual["fondo_panel"]
            texto_p=self._tema_actual["texto_panel"]
    
            self._ventana_prinicipal.config(bg=fondo_v)   #RECORDAR de dibujar: bg=color de fondo
            self._panel_superior.config(bg=fondo_p)
            self._etiqueta_nivel.config(bg=fondo_p, fg=texto_p) #RECORDAR de dibujar: fg= color del texto
            self._etiqueta_cara_nivel.config(bg=fondo_p)
            self._etiqueta_tiempo.config(bg=fondo_p, fg=self._tema_actual["color_tiempo"])
            self._marco_tablero.config(bg=self._tema_actual["borde_tablero"])
            self._limpiar_banner_alerta()
    
            clave_icono=self._tema_actual["icono_nivel"]
            imagen_cara=self._imagenes.caras_nivel.get(clave_icono)
            if imagen_cara is not None:
                self._etiqueta_cara_nivel.config(image=imagen_cara,text="")
            else:
                respaldos={"easy": "🙂","hard": "😠","demon": "😈"} #Respaldo por si no descargo el pillow
                self._etiqueta_cara_nivel.config(
                    image="",text=respaldos.get(clave_icono, ""),font=("Arial", 14)
                )

    def _limpiar_banner_alerta(self):
            self._etiqueta_mensaje.config(
                text="",
                bg=self._tema_actual["fondo_ventana"],
                fg=self._tema_actual["texto_panel"],
            )

    def _al_elegir_nivel(self, evento):
        self._nueva_partida()

    def _nueva_partida(self):
        """
        Obtiene el texto del selector (.get()), pinta los colores de ese tema y 
        le pide al Controlador que cree el tablero nuevo
        """
        nombre_nivel = self._variable_nivel.get()
        self._aplicar_tema_ventana(nombre_nivel)
        self._controlador.new_game(nombre_nivel)

    def _clic_izquierdo(self, fila, columna):
        if self._bloqueado: #Revisa si la partida ya termino
            return
        self._registrar_jugada() #Es para que empiece el temporizador en el primer clic
        self._controlador.descubrir_casilla(fila, columna) #Para la acción

    def _clic_derecho(self, fila, columna):
        if self._bloqueado: #Revisa si la partida ya termino
            return
        self._registrar_jugada() #Es para que empiece el temporizador en el primer clic
        self._controlador.alternar_bandera(fila, columna) #Para la acción

    def _registrar_jugada(self):
        """Inicia el temporizador únicamente en la primera jugada"""
        if not self._hubo_primera_jugada: 
            self._hubo_primera_jugada=True
            self._temporizador.iniciar()

    def _terminar_partida(self, mensaje, fondo_alerta):
        """Detiene el reloj, bloquea clics y pinta el banner con letras blancas sobre fondo verde o rojo"""
        self._temporizador.detener()
        self._bloqueado=True
        self._etiqueta_mensaje.config(text=mensaje,bg=fondo_alerta,fg="#FFFFFF")

    def _mostrar_tiempo(self, segundos):
        self._etiqueta_tiempo.config(text=f"Tiempo: {segundos} s")

    def _cerrar(self):
        """Detiene el reloj y cierra la ventana por completo"""
        self._temporizador.detener()
        self._ventana_prinicipal.destroy()
