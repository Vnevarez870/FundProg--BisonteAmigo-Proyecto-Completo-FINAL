"""
Bucle principal de Bizonte Amigo. Coordina las 5 habitaciones, las
5 barras de estado, la tienda, los almacenes, el arrastre de objetos de
alimentación/pociones/higiene y la Zona de Juegos.
"""

import pygame
import Constantes
from Bizonte import Bizonte
from ComidaArrastrable import ComidaArrastrable
from SistemasPou import SistemasPou
from MiniJuegos import MiniJuegos

# [BLOQUE - METODOS]
# Inicializa Pygame, audio, ventana principal de 610x800 y tipografías.
pygame.init()
pygame.mixer.init()

pantalla = pygame.display.set_mode((Constantes.ANCHO, Constantes.ALTO))
pygame.display.set_caption("Bizonte Amigo")

fuente_ui = pygame.font.SysFont("arial", 15, bold=True)
fuente_icono = pygame.font.SysFont("arial", 12, bold=True)
fuente_tit = pygame.font.SysFont("arial", 20, bold=True)
fuente_sala = pygame.font.SysFont("arial", 22, bold=True)


# [BLOQUE - METODOS E IF]
# Carga un efecto de sonido desde disco.
def cargar_efecto(ruta):
    if not ruta:
        return None
    try:
        snd = pygame.mixer.Sound(ruta)
        snd.set_volume(0.75)
        return snd
    except (pygame.error, FileNotFoundError):
        return None


# [BLOQUE - METODOS E IF]
# Carga y escala una imagen manteniendo su proporción.
def cargar_imagen_proporcional(ruta, lado_max):
    if not ruta:
        return None
    try:
        img = pygame.image.load(ruta).convert_alpha()
        w, h = img.get_size()
        escala = lado_max / max(1, max(w, h))
        return pygame.transform.smoothscale(img, (max(1, int(w * escala)), max(1, int(h * escala))))
    except (pygame.error, FileNotFoundError):
        return None


# [BLOQUE - METODOS E IF/ELSE]
# Dibuja un botón con icono escalado y etiqueta de texto debajo.
def dibujar_boton_icono_etiqueta(ventana, rect_boton, imagen_icono, etiqueta):
    if imagen_icono is not None:
        w, h = imagen_icono.get_size()
        escala = min((rect_boton.width - 6) / max(1, w), (rect_boton.height - 24) / max(1, h))
        img_esc = pygame.transform.smoothscale(imagen_icono, (max(1, int(w * escala)), max(1, int(h * escala))))
        rect_img = img_esc.get_rect(midtop=(rect_boton.centerx, rect_boton.y))
        ventana.blit(img_esc, rect_img.topleft)
        y_etq = rect_img.bottom + 3
    else:
        pygame.draw.rect(ventana, (65, 65, 78), rect_boton, border_radius=10)
        pygame.draw.rect(ventana, Constantes.BLANCO, rect_boton, width=2, border_radius=10)
        y_etq = rect_boton.bottom + 4

    txt_sombra = fuente_ui.render(etiqueta, True, Constantes.NEGRO)
    txt_lbl = fuente_ui.render(etiqueta, True, Constantes.BLANCO)
    rect_lbl = txt_lbl.get_rect(midtop=(rect_boton.centerx, y_etq))
    ventana.blit(txt_sombra, rect_lbl.move(1, 1))
    ventana.blit(txt_lbl, rect_lbl)


# [BLOQUE - METODOS E IF/ELSE]
# Dibuja al bizonte normal o con tinte oscuro cuando la luz está apagada.
def dibujar_bisonte_con_luz(ventana, bisonte, luz_apagada):
    if luz_apagada:
        copia_oscura = bisonte.imagen.copy()
        tinte = pygame.Surface(copia_oscura.get_size(), pygame.SRCALPHA)
        tinte.fill((145, 155, 185, 255))
        copia_oscura.blit(tinte, (0, 0), special_flags=pygame.BLEND_RGBA_MULT)
        ventana.blit(copia_oscura, bisonte.forma.topleft)
    else:
        bisonte.dibujar(ventana)


# [BLOQUE - ARREGLO (DICCIONARIO) Y CICLO FOR]
# Carga los efectos de sonido cortos excluyendo las pistas musicales.
sonidos = {
    clave: cargar_efecto(ruta) for clave, ruta in Constantes.RUTAS_SONIDOS.items()
    if clave not in ("musica_fondo", "menu_juegos", "juego_sky", "juego_jumping", "juego_clasic", "juego_memo")
}


# [BLOQUE - METODOS E IF/ELSE]
# Reproduce el audio de beber o comer según la categoría del alimento.
def reproducir_sonido_consumo_alimento(item):
    if item is None:
        return
    clave_snd = "bebida" if item.get("categoria") == "Bebidas" else "comer"
    if sonidos.get(clave_snd) is not None:
        sonidos[clave_snd].play()


# [BLOQUE - METODOS]
# Reproduce una pista de música en bucle infinito.
def reproducir_musica(ruta, volumen=0.4):
    try:
        pygame.mixer.music.load(ruta)
        pygame.mixer.music.set_volume(volumen)
        pygame.mixer.music.play(-1)
    except (pygame.error, FileNotFoundError):
        pass


# [BLOQUE - METODOS Y BOOLEANOS]
# Activa o detiene el audio ambiental de tienda o refrigerador según el modal.
def controlar_ambientes_modales(modal, sala, luz_encendida):
    tienda_activa = (modal == "tienda") and luz_encendida
    refri_activo = (modal == "almacen") and (sala == "cocina") and luz_encendida

    snd_t = sonidos.get("tienda")
    if snd_t is not None:
        if tienda_activa and snd_t.get_num_channels() == 0:
            snd_t.play(loops=-1)
        elif not tienda_activa and snd_t.get_num_channels() > 0:
            snd_t.stop()

    snd_r = sonidos.get("ambience_refri")
    if snd_r is not None:
        if refri_activo and snd_r.get_num_channels() == 0:
            snd_r.play(loops=-1)
        elif not refri_activo and snd_r.get_num_channels() > 0:
            snd_r.stop()


# [BLOQUE - METODOS E IF/ELIF]
# Cierra el modal abierto y restaura el audio correspondiente.
def cerrar_modal_actual(modal_actual, sala_actual, luz_encendida):
    if modal_actual == "tienda":
        controlar_ambientes_modales("ninguno", sala_actual, luz_encendida)
        if luz_encendida:
            reproducir_musica(Constantes.RUTAS_SONIDOS["musica_fondo"], volumen=0.4)
    elif modal_actual == "almacen" and sala_actual == "cocina":
        if sonidos.get("cerrar_refri") is not None:
            sonidos["cerrar_refri"].play()
    return "ninguno"


# [BLOQUE - METODOS, CICLO FOR Y ARREGLOS]
# Carga los fondos de las habitaciones y los iconos de las 5 barras.
reproducir_musica(Constantes.RUTAS_SONIDOS["musica_fondo"], volumen=0.4)

fondos_salas = {}
for clave, ruta in Constantes.IMAGENES_SALAS.items():
    try:
        img = pygame.image.load(ruta).convert()
        fondos_salas[clave] = pygame.transform.scale(img, (Constantes.ANCHO, Constantes.ALTO))
    except (pygame.error, FileNotFoundError):
        sup = pygame.Surface((Constantes.ANCHO, Constantes.ALTO))
        sup.fill((225, 205, 180))
        fondos_salas[clave] = sup

iconos_cargados = []
for ruta in Constantes.RUTAS_ICONOS_BARRAS:
    try:
        img_icono = pygame.image.load(ruta).convert_alpha()
        iconos_cargados.append(pygame.transform.scale(img_icono, (24, 24)))
    except (pygame.error, FileNotFoundError):
        iconos_cargados.append(None)

jugador = Bizonte(Constantes.ANCHO // 2, Constantes.ALTO // 2 + 12, ruta_imagen=Constantes.IMAGEN_BISONTE_NORMAL)

cuadro_arrastre = ComidaArrastrable(
    Constantes.COMIDA_INICIAL_X, Constantes.COMIDA_INICIAL_Y, Constantes.COMIDA_ANCHO, Constantes.COMIDA_ALTO
)
cuadro_regadera = ComidaArrastrable(56, 612, 268, 186)
cuadro_regadera.establecer_imagen(Constantes.IMAGEN_REGADERA_ESTATICA, ruta_arrastrando=Constantes.IMAGEN_REGADERA_ARRASTRE)
cuadro_jabon = ComidaArrastrable(414, 587, 152, 144)
cuadro_jabon.establecer_imagen(Constantes.IMAGEN_JABON)

sistemas_pou = SistemasPou(Constantes.ANCHO, Constantes.ALTO)
mini_juegos = MiniJuegos(Constantes.ANCHO, Constantes.ALTO)

img_moneda = cargar_imagen_proporcional(Constantes.IMAGEN_MONEDA, 96)
img_btn_tienda = cargar_imagen_proporcional(Constantes.IMAGEN_BOTON_TIENDA, 114)
img_btn_juegos = cargar_imagen_proporcional(Constantes.IMAGEN_BOTON_JUEGOS, 142)
imgs_btn_almacen = {
    "cocina": cargar_imagen_proporcional(Constantes.IMAGENES_BOTONES_ALMACEN["cocina"], 114),
    "laboratorio": cargar_imagen_proporcional(Constantes.IMAGENES_BOTONES_ALMACEN["laboratorio"], 114),
}

indice_sala = 0
modal_abierto = "ninguno"
categoria_tienda = "Saludables"
comida_seleccionada = None
pocion_seleccionada = None

rect_lampara = pygame.Rect(14, 255, 88, 175)
btn_flecha_izq = pygame.Rect(156, 108, 42, 34)
btn_flecha_der = pygame.Rect(Constantes.ANCHO - 198, 108, 42, 34)
btn_almacen = pygame.Rect(28, 548, Constantes.BOTON_ACCESO_ANCHO, Constantes.BOTON_ACCESO_ALTO)
btn_tienda = pygame.Rect(Constantes.ANCHO - 28 - Constantes.BOTON_ACCESO_ANCHO, 548, Constantes.BOTON_ACCESO_ANCHO, Constantes.BOTON_ACCESO_ALTO)
btn_juegos = pygame.Rect(Constantes.ANCHO // 2 - Constantes.BOTON_JUEGOS_ANCHO // 2, 536, Constantes.BOTON_JUEGOS_ANCHO, Constantes.BOTON_JUEGOS_ALTO)

reloj = pygame.time.Clock()
run = True

# [BLOQUE - CICLO WHILE PRINCIPAL]
# Ejecuta el bucle principal del juego: actualiza estados, dibuja y lee eventos.
while run:
    reloj.tick(60)
    ahora_ms = pygame.time.get_ticks()
    sala_actual = Constantes.ORDEN_SALAS[indice_sala]
    esta_dormido = not jugador.luz_encendida

    jugador.actualizar_barras(Constantes.CONFIG_BARRAS)
    if esta_dormido:
        jugador.valores["energia"] = min(100.0, jugador.valores.get("energia", 0.0) + 0.08)

    # [BLOQUE - IF, CICLO FOR CON BREAK Y BOOLEANOS]
    # Delega el dibujado y los eventos cuando la Zona de Juegos está abierta.
    if mini_juegos.menu_activo:
        controlar_ambientes_modales("ninguno", sala_actual, True)
        mini_juegos.dibujar_menu(pantalla, jugador, fuente_tit, fuente_ui, ahora_ms)
        for evento_mj in pygame.event.get():
            if mini_juegos.manejar_evento_menu(
                evento_mj, jugador, reloj, fuente_tit, fuente_ui,
                reproducir_musica, Constantes.RUTAS_SONIDOS["musica_fondo"], ahora_ms,
            ) == "SALIR":
                run = False
                break
        pygame.display.update()
        continue

    controlar_ambientes_modales(modal_abierto, sala_actual, jugador.luz_encendida)

    # [BLOQUE - IF/ELSE]
    # Dibuja el fondo de la habitación actual y la oscuridad si el dormitorio está apagado.
    clave_fondo = ("dormitorio_encendido" if jugador.luz_encendida else "dormitorio_apagado") if sala_actual == "dormitorio" else sala_actual
    pantalla.blit(fondos_salas[clave_fondo], (0, 0))

    if sala_actual == "dormitorio" and esta_dormido:
        oscuridad = pygame.Surface((Constantes.ANCHO, Constantes.ALTO), pygame.SRCALPHA)
        oscuridad.fill((12, 16, 36, 110))
        pantalla.blit(oscuridad, (0, 0))

    dibujar_bisonte_con_luz(pantalla, jugador, luz_apagada=(sala_actual == "dormitorio" and esta_dormido))

    # [BLOQUE - IF/ELSE]
    # Dibuja el contador de monedas en la esquina superior izquierda.
    moneda_caja = pygame.Rect(4, 8, 96, 96)
    if img_moneda is not None:
        rect_m_cent = img_moneda.get_rect(center=moneda_caja.center)
        pantalla.blit(img_moneda, rect_m_cent.topleft)
        x_texto_mon = rect_m_cent.right - 6
    else:
        pygame.draw.circle(pantalla, Constantes.DORADO, moneda_caja.center, 38)
        pygame.draw.circle(pantalla, Constantes.NEGRO, moneda_caja.center, 38, width=2)
        x_texto_mon = moneda_caja.right - 6

    txt_mon = fuente_sala.render(str(jugador.monedas), True, Constantes.BLANCO)
    txt_mon_sombra = fuente_sala.render(str(jugador.monedas), True, Constantes.NEGRO)
    rect_mon_txt = txt_mon.get_rect(midleft=(x_texto_mon, moneda_caja.centery))
    pantalla.blit(txt_mon_sombra, rect_mon_txt.move(2, 2))
    pantalla.blit(txt_mon, rect_mon_txt)

    # [BLOQUE - CICLO FOR E IF/ELSE]
    # Dibuja las 5 barras de estado superiores y sus iconos.
    ancho_barra, alto_barra, separacion = 54, 66, 7
    for i, (clave, etiqueta, color_relleno, _vel) in enumerate(Constantes.CONFIG_BARRAS):
        bx = 166 + i * (ancho_barra + separacion)
        by = 20
        rect_barra = pygame.Rect(bx, by, ancho_barra, alto_barra)
        pygame.draw.rect(pantalla, Constantes.GRIS_FONDO_BARRA, rect_barra, border_radius=8)

        alto_relleno = int((jugador.valores[clave] / 100.0) * alto_barra)
        if alto_relleno > 0:
            rect_relleno = pygame.Rect(bx, by + (alto_barra - alto_relleno), ancho_barra, alto_relleno)
            pygame.draw.rect(pantalla, color_relleno, rect_relleno, border_radius=8)

        pygame.draw.rect(pantalla, Constantes.NEGRO, rect_barra, width=2, border_radius=8)

        zona_icono = pygame.Rect(0, 0, 30, 30)
        zona_icono.center = rect_barra.center
        pygame.draw.rect(pantalla, Constantes.GRIS_ZONA_ICONO, zona_icono, border_radius=6)
        pygame.draw.rect(pantalla, Constantes.NEGRO, zona_icono, width=2, border_radius=6)

        if i < len(iconos_cargados) and iconos_cargados[i] is not None:
            pantalla.blit(iconos_cargados[i], iconos_cargados[i].get_rect(center=zona_icono.center))
        else:
            txt_ico = fuente_icono.render(etiqueta, True, Constantes.NEGRO)
            pantalla.blit(txt_ico, txt_ico.get_rect(center=zona_icono.center))

    # [BLOQUE - CICLO FOR]
    # Dibuja las flechas < y > de cambio de sala y el título de la sala.
    for btn_f, sim in ((btn_flecha_izq, "<"), (btn_flecha_der, ">")):
        pygame.draw.rect(pantalla, Constantes.BLANCO, btn_f, border_radius=6)
        pygame.draw.rect(pantalla, Constantes.NEGRO, btn_f, width=2, border_radius=6)
        pantalla.blit(fuente_sala.render(sim, True, Constantes.NEGRO), (btn_f.x + 13, btn_f.y + 3))

    txt_sala = fuente_tit.render(sala_actual.replace("_", " ").upper(), True, Constantes.BLANCO)
    pantalla.blit(txt_sala, txt_sala.get_rect(center=(Constantes.ANCHO // 2, 125)))

    usa_arrastre_simple = False
    nombre_item_arrastre = ""
    cantidad_item_arrastre = None
    item_activo_para_consumir = None
    ruta_imagen_arrastre = ""

    # [BLOQUE - SWITCH (MATCH-CASE) E IF]
    # Muestra los controles interactivos propios de la habitación activa.
    match sala_actual:
        case "cocina":
            usa_arrastre_simple = True
            if comida_seleccionada is not None:
                nombre_item_arrastre = comida_seleccionada["nombre"]
                cantidad_item_arrastre = jugador.inventario_comida.get(comida_seleccionada["id"], 0)
                item_activo_para_consumir = comida_seleccionada
                ruta_imagen_arrastre = comida_seleccionada.get("imagen", "")
            dibujar_boton_icono_etiqueta(pantalla, btn_almacen, imgs_btn_almacen.get("cocina"), "Refrigerador")
            dibujar_boton_icono_etiqueta(pantalla, btn_tienda, img_btn_tienda, "Tienda")

        case "laboratorio":
            usa_arrastre_simple = True
            if pocion_seleccionada is not None:
                nombre_item_arrastre = pocion_seleccionada["nombre"]
                cantidad_item_arrastre = jugador.inventario_pociones.get(pocion_seleccionada["id"], 0)
                item_activo_para_consumir = pocion_seleccionada
                ruta_imagen_arrastre = pocion_seleccionada.get("imagen", "")
            dibujar_boton_icono_etiqueta(pantalla, btn_almacen, imgs_btn_almacen.get("laboratorio"), "Estanteria")
            dibujar_boton_icono_etiqueta(pantalla, btn_tienda, img_btn_tienda, "Tienda")

        case "sala":
            dibujar_boton_icono_etiqueta(pantalla, btn_juegos, img_btn_juegos, "Juegos")

        case "sanitario":
            cuadro_regadera.dibujar(pantalla, fuente_ui, es_herramienta=True, ahora_ms=ahora_ms)
            cuadro_jabon.dibujar(pantalla, fuente_ui, es_herramienta=True, ahora_ms=ahora_ms)

    # [BLOQUE - IF/ELIF]
    # Dibuja el objeto arrastrable seleccionado y el modal activo (tienda o almacén).
    if usa_arrastre_simple:
        cuadro_arrastre.establecer_imagen(ruta_imagen_arrastre)
        cuadro_arrastre.dibujar(pantalla, fuente_ui, nombre_item=nombre_item_arrastre, cantidad=cantidad_item_arrastre, ahora_ms=ahora_ms)

    botones_cat, botones_compra, botones_sel = [], [], []
    if modal_abierto == "tienda":
        botones_cat, botones_compra = sistemas_pou.dibujar_tienda(pantalla, sala_actual, categoria_tienda, fuente_tit, fuente_ui)
    elif modal_abierto == "almacen":
        botones_sel = sistemas_pou.dibujar_almacen(pantalla, sala_actual, jugador, fuente_tit, fuente_ui)

    # [BLOQUE - CICLO FOR, IF/ELIF/ELSE, SWITCH (MATCH-CASE), BREAK Y BOOLEANOS]
    # Procesa clics, arrastre de objetos y cierre de ventana.
    for event in pygame.event.get():
        accion_evento = "NINGUNA"

        if event.type == pygame.QUIT:
            accion_evento = "SALIR"
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            pos = event.pos
            if modal_abierto != "ninguno":
                if sistemas_pou.boton_cerrar.collidepoint(pos):
                    modal_abierto = cerrar_modal_actual(modal_abierto, sala_actual, jugador.luz_encendida)
                else:
                    for rect_c, cat_nombre in botones_cat:
                        if rect_c.collidepoint(pos):
                            categoria_tienda = cat_nombre
                    for rect_b, item_obj, dest in botones_compra:
                        if rect_b.collidepoint(pos):
                            if jugador.comprar_item(item_obj, destino=dest):
                                if jugador.luz_encendida and sonidos.get("comprar") is not None:
                                    sonidos["comprar"].play()
                    for rect_s, item_sel in botones_sel:
                        if rect_s.collidepoint(pos):
                            if sala_actual == "laboratorio":
                                pocion_seleccionada = item_sel
                            else:
                                comida_seleccionada = item_sel
                            modal_abierto = cerrar_modal_actual(modal_abierto, sala_actual, jugador.luz_encendida)
            else:
                if sala_actual == "dormitorio" and rect_lampara.collidepoint(pos):
                    jugador.luz_encendida = not jugador.luz_encendida
                    if sonidos.get("lampara") is not None:
                        sonidos["lampara"].play()
                    if not jugador.luz_encendida:
                        modal_abierto = "ninguno"
                        controlar_ambientes_modales("ninguno", sala_actual, False)
                        pygame.mixer.music.stop()
                    else:
                        reproducir_musica(Constantes.RUTAS_SONIDOS["musica_fondo"], volumen=0.4)
                elif esta_dormido:
                    pass
                elif btn_flecha_izq.collidepoint(pos) or btn_flecha_der.collidepoint(pos):
                    paso = -1 if btn_flecha_izq.collidepoint(pos) else 1
                    modal_abierto = cerrar_modal_actual(modal_abierto, sala_actual, jugador.luz_encendida)
                    indice_sala = (indice_sala + paso) % len(Constantes.ORDEN_SALAS)
                    cuadro_arrastre.volver_al_origen()
                    cuadro_regadera.volver_al_origen()
                    cuadro_jabon.volver_al_origen()
                    if sonidos.get("caminar") is not None:
                        sonidos["caminar"].play()
                elif sala_actual == "sala" and btn_juegos.collidepoint(pos):
                    if sonidos.get("boton_juego") is not None:
                        sonidos["boton_juego"].play()
                    mini_juegos.abrir_menu(reproducir_musica, Constantes.RUTAS_SONIDOS["menu_juegos"])
                elif sala_actual in ("cocina", "laboratorio") and btn_tienda.collidepoint(pos):
                    modal_abierto = "tienda"
                    pygame.mixer.music.stop()
                    if sonidos.get("abrir_tienda") is not None:
                        sonidos["abrir_tienda"].play()
                elif sala_actual in ("cocina", "laboratorio") and btn_almacen.collidepoint(pos):
                    modal_abierto = "almacen"
                    snd_alm = sonidos.get("abrir_refri") if sala_actual == "cocina" else sonidos.get("almacen")
                    if snd_alm is not None:
                        snd_alm.play()
                elif sala_actual == "sanitario":
                    cuadro_regadera.iniciar_arrastre(pos, disponible=True)
                    cuadro_jabon.iniciar_arrastre(pos, disponible=True)
                elif usa_arrastre_simple:
                    disp = item_activo_para_consumir is not None and (cantidad_item_arrastre is not None and cantidad_item_arrastre > 0)
                    cuadro_arrastre.iniciar_arrastre(pos, disponible=disp)

        elif event.type == pygame.MOUSEMOTION:
            if sala_actual == "sanitario":
                for herr in (cuadro_regadera, cuadro_jabon):
                    if herr.arrastrando:
                        herr.actualizar_arrastre(event.pos)
                        accion_evento = "ARRASTRANDO"
                        break
            elif cuadro_arrastre.arrastrando:
                cuadro_arrastre.actualizar_arrastre(event.pos)
                accion_evento = "ARRASTRANDO"

        elif event.type == pygame.MOUSEBUTTONUP and event.button == 1:
            if cuadro_regadera.arrastrando or cuadro_jabon.arrastrando or cuadro_arrastre.arrastrando:
                accion_evento = "SOLTAR_ITEM"

        match accion_evento:
            case "SALIR":
                run = False
                break
            case "ARRASTRANDO":
                if sala_actual == "sanitario":
                    for herr in (cuadro_regadera, cuadro_jabon):
                        if herr.arrastrando and herr.esta_cerca_del_bisonte(jugador.forma, distancia_max=45):
                            jugador.limpiar_con_herramienta(incremento=0.5)
                elif cuadro_arrastre.esta_cerca_del_bisonte(jugador.forma, distancia_max=34):
                    if sala_actual == "cocina" and item_activo_para_consumir is not None:
                        if jugador.consumir_comida(item_activo_para_consumir):
                            reproducir_sonido_consumo_alimento(item_activo_para_consumir)
                        cuadro_arrastre.volver_al_origen()
                    elif sala_actual == "laboratorio" and item_activo_para_consumir is not None:
                        if jugador.consumir_pocion(item_activo_para_consumir):
                            if sonidos.get("pocion") is not None:
                                sonidos["pocion"].play()
                        cuadro_arrastre.volver_al_origen()
            case "SOLTAR_ITEM":
                for obj_a in (cuadro_arrastre, cuadro_regadera, cuadro_jabon):
                    obj_a.volver_al_origen()

    pygame.display.update()

pygame.quit()