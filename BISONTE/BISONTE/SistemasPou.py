"""
Renderiza las ventanas modales de Tienda (comida y pociones) y de
Almacén (refrigerador y estantería) y retorna las áreas clicables.
"""

import pygame
import Constantes


class SistemasPou:

    # [BLOQUE - METODOS Y ARREGLO (DICCIONARIO)]
    # Define el marco modal, botón de cierre y diccionario de caché de imágenes.
    def __init__(self, ancho_ventana, alto_ventana):
        self.panel_rect = pygame.Rect(32, 140, ancho_ventana - 64, 416)
        self.boton_cerrar = pygame.Rect(self.panel_rect.right - 38, self.panel_rect.top + 10, 28, 28)
        self._cache_imgs = {}

    # [BLOQUE - METODOS E IF]
    # Carga y almacena en caché las miniaturas escaladas de cada artículo.
    def _obtener_imagen(self, ruta_img, lado_max):
        if not ruta_img:
            return None
        clave = (ruta_img, lado_max)
        if clave in self._cache_imgs:
            return self._cache_imgs[clave]
        try:
            raw = pygame.image.load(ruta_img).convert_alpha()
            w, h = raw.get_size()
            escala = lado_max / max(1, max(w, h))
            escalada = pygame.transform.smoothscale(raw, (max(1, int(w * escala)), max(1, int(h * escala))))
        except (pygame.error, FileNotFoundError):
            escalada = None
        self._cache_imgs[clave] = escalada
        return escalada

    # [BLOQUE - METODOS]
    # Dibuja el panel base, el título de la ventana y el botón de cerrar "X".
    def _dibujar_marco(self, ventana, titulo, fuente_tit, fuente_ui, color_fondo, color_borde, color_titulo):
        pygame.draw.rect(ventana, color_fondo, self.panel_rect, border_radius=14)
        pygame.draw.rect(ventana, color_borde, self.panel_rect, width=2, border_radius=14)

        txt_tit = fuente_tit.render(titulo, True, color_titulo)
        ventana.blit(txt_tit, (self.panel_rect.x + 18, self.panel_rect.y + 13))

        pygame.draw.rect(ventana, (200, 60, 60), self.boton_cerrar, border_radius=6)
        txt_x = fuente_ui.render("X", True, Constantes.BLANCO)
        ventana.blit(txt_x, txt_x.get_rect(center=self.boton_cerrar.center))

    # [BLOQUE - METODOS, SWITCH (MATCH-CASE), CICLO FOR E IF/ELSE]
    # Muestra la tienda correspondiente a la habitación actual (comida o pociones).
    def dibujar_tienda(self, ventana, sala_actual, categoria_activa, fuente_tit, fuente_ui):
        botones_compra, botones_cat = [], []

        match sala_actual:
            case "cocina":
                self._dibujar_marco(ventana, "TIENDA DE COMIDA", fuente_tit, fuente_ui, (235, 244, 252), (135, 175, 210), (25, 40, 60))
                cat_x, cat_y = self.panel_rect.x + 12, self.panel_rect.y + 44
                for cat in Constantes.CATEGORIAS_COMIDA:
                    rect_cat = pygame.Rect(cat_x, cat_y, 130, 26)
                    activa = cat == categoria_activa
                    pygame.draw.rect(ventana, (65, 145, 215) if activa else (210, 224, 238), rect_cat, border_radius=6)
                    pygame.draw.rect(ventana, (110, 150, 185), rect_cat, width=1, border_radius=6)
                    txt_c = fuente_ui.render(cat, True, Constantes.BLANCO if activa else (30, 45, 65))
                    ventana.blit(txt_c, txt_c.get_rect(center=rect_cat.center))
                    botones_cat.append((rect_cat, cat))
                    cat_x += 134

                items_filtrados = [it for it in Constantes.CATALOGO_ALIMENTOS if it["categoria"] == categoria_activa]
                self._dibujar_lista_items(ventana, items_filtrados, "comida", fuente_ui, botones_compra, y_inicio=76, estilo_tema="refrigerador")

            case "laboratorio":
                self._dibujar_marco(ventana, "TIENDA DE POCIONES", fuente_tit, fuente_ui, (218, 236, 248), (110, 175, 210), (22, 42, 62))
                self._dibujar_lista_items(ventana, Constantes.CATALOGO_POCIONES, "pocion", fuente_ui, botones_compra, y_inicio=50, estilo_tema="laboratorio")

        return botones_cat, botones_compra

    # [BLOQUE - METODOS E IF/ELSE]
    # Dibuja el icono de moneda junto al precio del producto.
    def _dibujar_precio_moneda(self, ventana, x, center_y, precio, fuente_ui, color_texto):
        img_mon = self._obtener_imagen(Constantes.IMAGEN_MONEDA, 44)
        if img_mon is not None:
            rect_m = img_mon.get_rect(midleft=(x, center_y))
            ventana.blit(img_mon, rect_m.topleft)
            txt_p = fuente_ui.render(str(precio), True, color_texto)
            ventana.blit(txt_p, txt_p.get_rect(midleft=(rect_m.right + 6, center_y)))
        else:
            pygame.draw.circle(ventana, Constantes.DORADO, (x + 16, center_y), 16)
            txt_p = fuente_ui.render(str(precio), True, color_texto)
            ventana.blit(txt_p, txt_p.get_rect(midleft=(x + 36, center_y)))

    # [BLOQUE - METODOS, CICLO FOR CON BREAK E IF/ELSE]
    # Dibuja las filas de artículos comprables dentro del panel.
    def _dibujar_lista_items(self, ventana, lista_items, destino, fuente_ui, botones_compra, y_inicio, estilo_tema="refrigerador"):
        y = self.panel_rect.y + y_inicio
        alto_recuadro, separacion_recuadro, lado_imagen = 74, 7, 62

        if estilo_tema == "refrigerador":
            bg_fila, borde_fila, color_txt = (248, 252, 255), (165, 198, 225), (25, 40, 58)
        else:
            bg_fila, borde_fila, color_txt = (238, 248, 255), (130, 180, 212), (22, 38, 56)

        for item in lista_items:
            if y + alto_recuadro > self.panel_rect.bottom - 10:
                break

            fila = pygame.Rect(self.panel_rect.x + 12, y, self.panel_rect.width - 24, alto_recuadro)
            pygame.draw.rect(ventana, bg_fila, fila, border_radius=10)
            pygame.draw.rect(ventana, borde_fila, fila, width=2, border_radius=10)

            zona_img = pygame.Rect(fila.x + 8, fila.centery - lado_imagen // 2, lado_imagen, lado_imagen)
            img_art = self._obtener_imagen(item.get("imagen", ""), lado_imagen)
            if img_art is not None:
                ventana.blit(img_art, img_art.get_rect(center=zona_img.center))

            ventana.blit(fuente_ui.render(item["nombre"], True, color_txt), (zona_img.right + 12, fila.centery - 9))
            self._dibujar_precio_moneda(ventana, fila.right - 190, fila.centery, item["precio"], fuente_ui, color_txt)

            btn_comp = pygame.Rect(fila.right - 98, fila.centery - 16, 88, 32)
            pygame.draw.rect(ventana, (50, 185, 80), btn_comp, border_radius=7)
            txt_btn = fuente_ui.render("Comprar", True, Constantes.BLANCO)
            ventana.blit(txt_btn, txt_btn.get_rect(center=btn_comp.center))
            botones_compra.append((btn_comp, item, destino))

            y += alto_recuadro + separacion_recuadro

    # [BLOQUE - METODOS, IF/ELSE Y CICLO FOR CON BREAK]
    # Muestra los artículos disponibles en el inventario para elegirlos y arrastrarlos.
    def dibujar_almacen(self, ventana, sala_actual, jugador, fuente_tit, fuente_ui):
        botones_sel = []
        alto_recuadro, separacion_recuadro, lado_imagen = 62, 7, 52

        if sala_actual == "laboratorio":
            self._dibujar_marco(ventana, "ALMACEN DE POCIONES", fuente_tit, fuente_ui, (38, 62, 72), (110, 185, 195), (225, 250, 250))
            bg_fila, borde_fila, color_txt = (52, 82, 94), (115, 185, 195), (232, 250, 250)
            catalogo = Constantes.CATALOGO_POCIONES
            inventario = jugador.inventario_pociones
        else:
            self._dibujar_marco(ventana, "REFRIGERADOR", fuente_tit, fuente_ui, (242, 247, 252), (135, 175, 210), (25, 40, 60))
            bg_fila, borde_fila, color_txt = (255, 255, 255), (175, 205, 230), (25, 40, 58)
            catalogo = Constantes.CATALOGO_ALIMENTOS
            inventario = jugador.inventario_comida

        comprados = [it for it in catalogo if inventario.get(it["id"], 0) > 0]
        if not comprados:
            ventana.blit(fuente_ui.render("Almacen vacio. Compra articulos en la Tienda.", True, color_txt), (self.panel_rect.x + 20, self.panel_rect.y + 80))
            return botones_sel

        y = self.panel_rect.y + 54
        for item in comprados:
            if y + alto_recuadro > self.panel_rect.bottom - 10:
                break
            cant = inventario.get(item["id"], 0)
            fila = pygame.Rect(self.panel_rect.x + 12, y, self.panel_rect.width - 24, alto_recuadro)
            pygame.draw.rect(ventana, bg_fila, fila, border_radius=8)
            pygame.draw.rect(ventana, borde_fila, fila, width=2, border_radius=8)

            zona_img = pygame.Rect(fila.x + 8, fila.centery - lado_imagen // 2, lado_imagen, lado_imagen)
            img_art = self._obtener_imagen(item.get("imagen", ""), lado_imagen)
            if img_art is not None:
                ventana.blit(img_art, img_art.get_rect(center=zona_img.center))

            ventana.blit(fuente_ui.render(f"{item['nombre']}  x{cant}", True, color_txt), (zona_img.right + 12, fila.centery - 8))

            btn_sel = pygame.Rect(fila.right - 94, fila.centery - 15, 84, 30)
            pygame.draw.rect(ventana, (70, 135, 225), btn_sel, border_radius=6)
            txt_s = fuente_ui.render("Elegir", True, Constantes.BLANCO)
            ventana.blit(txt_s, txt_s.get_rect(center=btn_sel.center))
            botones_sel.append((btn_sel, item))
            y += alto_recuadro + separacion_recuadro

        return botones_sel