"""
Representa a la mascota Bizonte y administra sus monedas, inventarios
de comida y pociones, el desgaste y recuperación de sus 5 barras y el estado
de luz del dormitorio.
"""

import pygame


class Bizonte:

    # [BLOQUE - METODOS, BOOLEANOS Y ARREGLOS]
    # Crea el rectángulo del personaje, saldo inicial, inventarios y 5 barras al 100%.
    def __init__(self, x, y, ruta_imagen="Bison.png"):
        self.forma = pygame.Rect(0, 0, 255, 255)
        self.forma.center = (x, y)

        self.monedas = 500
        self.luz_encendida = True

        self.inventario_comida = {}
        self.inventario_pociones = {}
        self.cargar_apariencia(ruta_imagen)

        self.claves_barras = ["comida", "salud", "diversion", "energia", "sanidad"]
        self.valores = {clave: 100.0 for clave in self.claves_barras}

    # [BLOQUE - METODOS E IF/ELSE]
    # Carga y escala el sprite del bizonte; dibuja un cuadro base si falla la carga.
    def cargar_apariencia(self, ruta_imagen):
        try:
            imagen_cargada = pygame.image.load(ruta_imagen).convert_alpha()
            self.imagen = pygame.transform.scale(imagen_cargada, (self.forma.width, self.forma.height))
        except (pygame.error, FileNotFoundError):
            self.imagen = pygame.Surface((self.forma.width, self.forma.height), pygame.SRCALPHA)
            pygame.draw.rect(self.imagen, (120, 80, 50), self.imagen.get_rect(), border_radius=20)

    # [BLOQUE - METODOS, CICLO FOR E IF]
    # Descuenta la velocidad de desgaste de cada barra en cada fotograma.
    def actualizar_barras(self, config_barras):
        for clave, _etiqueta, _color, velocidad in config_barras:
            if clave in self.valores:
                self.valores[clave] -= velocidad
        self._limitar_barras()

    # [BLOQUE - METODOS, IF/ELIF Y BOOLEANOS]
    # Verifica saldo, resta el precio y suma 1 unidad al inventario correspondiente.
    def comprar_item(self, item, destino="comida"):
        precio = item["precio"]
        if self.monedas < precio:
            return False

        self.monedas -= precio
        item_id = item["id"]
        if destino == "comida":
            self.inventario_comida[item_id] = self.inventario_comida.get(item_id, 0) + 1
        elif destino == "pocion":
            self.inventario_pociones[item_id] = self.inventario_pociones.get(item_id, 0) + 1
        return True

    # [BLOQUE - METODOS, IF, CICLO FOR Y BOOLEANOS]
    # Gasta 1 alimento del inventario y aplica sus efectos en comida y demás stats.
    def consumir_comida(self, item):
        if item is None:
            return False
        item_id = item["id"]
        cantidad = self.inventario_comida.get(item_id, 0)
        if cantidad <= 0:
            return False

        self.inventario_comida[item_id] = cantidad - 1
        self.valores["comida"] += item.get("hambre", 0.0)
        for stat in ("salud", "diversion", "energia"):
            self.valores[stat] += item.get(stat, 0.0)
        self._limitar_barras()
        return True

    # [BLOQUE - METODOS, IF, SWITCH (MATCH-CASE) Y BOOLEANOS]
    # Gasta 1 poción del inventario y sube la barra indicada mediante match-case.
    def consumir_pocion(self, item):
        if item is None:
            return False
        item_id = item["id"]
        cantidad = self.inventario_pociones.get(item_id, 0)
        if cantidad <= 0:
            return False

        self.inventario_pociones[item_id] = cantidad - 1
        monto = float(item.get("cantidad_efecto", 0.0))
        match item.get("efecto_barra", ""):
            case "salud":
                self.valores["salud"] += monto
            case "energia":
                self.valores["energia"] += monto
            case "diversion":
                self.valores["diversion"] += monto

        self._limitar_barras()
        return True

    # [BLOQUE - METODOS]
    # Sube la barra de sanidad al frotar jabón o regadera sobre el bizonte.
    def limpiar_con_herramienta(self, incremento=0.5):
        self.valores["sanidad"] += incremento
        self._limitar_barras()

    # [BLOQUE - METODOS, CICLO FOR E IF/ELIF]
    # Mantiene todas las barras dentro del rango válido de 0.0 a 100.0.
    def _limitar_barras(self):
        for clave in self.claves_barras:
            if self.valores[clave] < 0.0:
                self.valores[clave] = 0.0
            elif self.valores[clave] > 100.0:
                self.valores[clave] = 100.0

    # [BLOQUE - METODOS]
    # Dibuja el sprite del bizonte en su posición actual.
    def dibujar(self, ventana):
        ventana.blit(self.imagen, self.forma.topleft)