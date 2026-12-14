"""
Centraliza las medidas de la ventana, rutas de imágenes y sonidos,
colores de interfaz, configuración de las 5 barras de estado y la carga del
catálogo de alimentos y pociones desde catalogo.json.
"""

import json
import os

ANCHO = 610
ALTO = 800

CARPETA_IMAGENES = "Imagenes"
CARPETA_SONIDOS = "Sonidos"


# [BLOQUE - METODOS E IF]
# Une un nombre de archivo con la carpeta Imagenes/ evitando duplicar la ruta.
def ruta_imagen(nombre_archivo):
    if not nombre_archivo or os.path.dirname(nombre_archivo):
        return nombre_archivo or ""
    return os.path.join(CARPETA_IMAGENES, nombre_archivo)


# [BLOQUE - METODOS E IF]
# Une un nombre de archivo con la carpeta Sonidos/ evitando duplicar la ruta.
def ruta_sonido(nombre_archivo):
    if not nombre_archivo or os.path.dirname(nombre_archivo):
        return nombre_archivo or ""
    return os.path.join(CARPETA_SONIDOS, nombre_archivo)


# [BLOQUE - ARREGLOS (TUPLAS RGB)]
# Paleta de colores RGB utilizada en barras, paneles y textos.
NEGRO = (0, 0, 0)
BLANCO = (255, 255, 255)
GRIS_FONDO_BARRA = (75, 75, 75)
GRIS_ZONA_ICONO = (225, 225, 225)
ROJO = (220, 50, 50)
NARANJA = (240, 150, 30)
VERDE = (60, 200, 80)
AMARILLO = (245, 215, 50)
CELESTE = (70, 175, 240)
DORADO = (255, 210, 40)

# [BLOQUE - ARREGLO (LISTA DE TUPLAS)]
# Define las 5 barras: (clave, etiqueta, color, caida_por_fotograma).
CONFIG_BARRAS = [
    ("comida", "COM", NARANJA, 0.008),
    ("salud", "SAL", ROJO, 0.005),
    ("diversion", "DIV", VERDE, 0.007),
    ("energia", "ENE", AMARILLO, 0.006),
    ("sanidad", "SAN", CELESTE, 0.005),
]

# [BLOQUE - ARREGLO (LISTA)]
# Categorías de alimentos mostradas en la tienda de la cocina.
CATEGORIAS_COMIDA = ["Saludables", "Comida Rapida", "Postres", "Bebidas"]

# [BLOQUE - ARREGLO (DICCIONARIO)]
# Asocia cada habitación o estado de luz con su imagen de fondo.
IMAGENES_SALAS = {
    "cocina": ruta_imagen("COSINA.jpg"),
    "laboratorio": ruta_imagen("LABORATORIO.jpg"),
    "sala": ruta_imagen("SALA PRIN.jpg"),
    "sanitario": ruta_imagen("BAÑO.jpg"),
    "dormitorio_encendido": ruta_imagen("DORMITORIO.jpg"),
    "dormitorio_apagado": ruta_imagen("DORMIAPAGADO.jpg"),
}

# [BLOQUE - ARREGLOS (DICCIONARIO Y LISTA)]
# Rutas de sprites de personajes, objetos, botones e iconos de barras.
IMAGEN_BISONTE_NORMAL = ruta_imagen("Bison.png")
IMAGEN_MONEDA = ruta_imagen("Moneda.png")
IMAGEN_JABON = ruta_imagen("Jabon.png")
IMAGEN_REGADERA_ESTATICA = ruta_imagen("NubeRe.png")
IMAGEN_REGADERA_ARRASTRE = ruta_imagen("Nube.gif")
IMAGEN_BOTON_TIENDA = ruta_imagen("Tienda.png")
IMAGEN_BOTON_JUEGOS = ruta_imagen("Control.png")
IMAGEN_PORTADA_LLUVIA = ruta_imagen("LluviaM.png")
IMAGEN_PORTADA_SALTO = ruta_imagen("SaltoI.png")
IMAGEN_PORTADA_MEMO = ruta_imagen("Memora.png")
IMAGEN_PPT_PIEDRA = ruta_imagen("Rock.png")
IMAGEN_PPT_PAPEL = ruta_imagen("Pape.png")
IMAGEN_PPT_TIJERA = ruta_imagen("Tije.png")
IMAGEN_PPT_NPC = ruta_imagen("NPC.png")

IMAGENES_BOTONES_ALMACEN = {
    "cocina": ruta_imagen("Refrigerador.png"),
    "laboratorio": ruta_imagen("Estanteria.png"),
}

RUTAS_ICONOS_BARRAS = [
    ruta_imagen("Hambre.png"),
    ruta_imagen("Salud.png"),
    ruta_imagen("FelicidadD.png"),
    ruta_imagen("EnergiaA.png"),
    ruta_imagen("Sanidad.png"),
]

# [BLOQUE - ARREGLO (DICCIONARIO)]
# Rutas de música y efectos de sonido activos (sin sonidos de regadera ni jabón).
RUTAS_SONIDOS = {
    "musica_fondo": ruta_sonido("Adopt.mp3"),
    "caminar": ruta_sonido("Caminar.mp3"),
    "comer": ruta_sonido("Comer.mp3"),
    "bebida": ruta_sonido("Bebidas.mp3"),
    "pocion": ruta_sonido("Pocion.mp3"),
    "abrir_tienda": ruta_sonido("EntrarTienda.mp3"),
    "tienda": ruta_sonido("AmbienceTien.mp3"),
    "comprar": ruta_sonido("Compra.mp3"),
    "abrir_refri": ruta_sonido("AbrirRe.mp3"),
    "ambience_refri": ruta_sonido("AmbienceRe.mp3"),
    "cerrar_refri": ruta_sonido("CerrarRe.mp3"),
    "almacen": ruta_sonido("Almacen.mp3"),
    "lampara": ruta_sonido("Lampara.mp3"),
    "boton_juego": ruta_sonido("Boton juego.mp3"),
    "menu_juegos": ruta_sonido("Menu juegos.mp3"),
    "juego_sky": ruta_sonido("Sky.mp3"),
    "juego_jumping": ruta_sonido("jumping.mp3"),
    "juego_clasic": ruta_sonido("clasic.mp3"),
    "juego_memo": ruta_sonido("Memo.mp3"),
    "ganar": ruta_sonido("Ganar.mp3"),
    "perder": ruta_sonido("Looser.mp3"),
}

# [BLOQUE - METODOS, CICLO FOR E IF]
# Lee catalogo.json y completa la ruta de imagen de cada alimento y poción.
try:
    with open("catalogo.json", "r", encoding="utf-8") as archivo_json:
        datos_catalogo = json.load(archivo_json)
except (FileNotFoundError, json.JSONDecodeError):
    datos_catalogo = {"alimentos": [], "pociones": []}


def _normalizar_catalogo(lista_items):
    for item in lista_items:
        if "imagen" in item:
            item["imagen"] = ruta_imagen(item["imagen"])
    return lista_items


CATALOGO_ALIMENTOS = _normalizar_catalogo(datos_catalogo.get("alimentos", []))
CATALOGO_POCIONES = _normalizar_catalogo(datos_catalogo.get("pociones", []))

# [BLOQUE - ARREGLO (LISTA) Y CONSTANTES DE MEDIDAS]
# Orden de las 5 habitaciones y dimensiones de botones y zona de arrastre.
ORDEN_SALAS = ["cocina", "laboratorio", "sala", "sanitario", "dormitorio"]

COMIDA_ANCHO = 124
COMIDA_ALTO = 118
COMIDA_INICIAL_X = ANCHO // 2 - (COMIDA_ANCHO // 2)
COMIDA_INICIAL_Y = 550

BOTON_ACCESO_ANCHO = 128
BOTON_ACCESO_ALTO = 134
BOTON_JUEGOS_ANCHO = 152
BOTON_JUEGOS_ALTO = 158