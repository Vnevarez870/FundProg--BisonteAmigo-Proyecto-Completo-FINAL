"""
Gestiona la Zona de Juegos y los 4 minijuegos en pantalla completa
(Lluvia de Monedas, Salto Infinito, Piedra Papel o Tijera vs NPC y Memorama).
"""

import math
import random
import pygame
import Constantes


class MiniJuegos:

    # [BLOQUE - METODOS, BOOLEANOS Y ARREGLOS]
    # Inicializa el estado del menú, sprites y rectángulos de las 4 tarjetas.
    def __init__(self, ancho_ventana, alto_ventana):
        self.ancho_ventana = ancho_ventana
        self.alto_ventana = alto_ventana

        self.menu_activo = False
        self.mensaje_cansado_hasta_ms = 0

        self.img_moneda = self._cargar_sprite(Constantes.IMAGEN_MONEDA, 56)
        self.img_bisonte = self._cargar_sprite(Constantes.IMAGEN_BISONTE_NORMAL, 64)
        self.img_portada_lluvia = self._cargar_sprite(Constantes.IMAGEN_PORTADA_LLUVIA, 152)
        self.img_portada_salto = self._cargar_sprite(Constantes.IMAGEN_PORTADA_SALTO, 152)
        self.img_portada_memo = self._cargar_sprite(Constantes.IMAGEN_PORTADA_MEMO, 152)
        self.img_ppt_piedra = self._cargar_sprite(Constantes.IMAGEN_PPT_PIEDRA, 84)
        self.img_ppt_papel = self._cargar_sprite(Constantes.IMAGEN_PPT_PAPEL, 84)
        self.img_ppt_tijera = self._cargar_sprite(Constantes.IMAGEN_PPT_TIJERA, 84)
        self.img_ppt_npc = self._cargar_sprite(Constantes.IMAGEN_PPT_NPC, 76)

        cw, ch, gap_x, gap_y = 252, 192, 24, 22
        start_x = (ancho_ventana - (cw * 2 + gap_x)) // 2
        start_y = 188

        self.btn_lluvia = pygame.Rect(start_x, start_y, cw, ch)
        self.btn_salto = pygame.Rect(start_x + cw + gap_x, start_y, cw, ch)
        self.btn_ppt = pygame.Rect(start_x, start_y + ch + gap_y, cw, ch)
        self.btn_memo = pygame.Rect(start_x + cw + gap_x, start_y + ch + gap_y, cw, ch)
        self.btn_volver_sala = pygame.Rect(ancho_ventana // 2 - 95, 682, 190, 48)

    # [BLOQUE - METODOS E IF]
    # Carga y escala un sprite conservando su relación de aspecto.
    def _cargar_sprite(self, ruta, lado_max):
        if not ruta:
            return None
        try:
            img = pygame.image.load(ruta).convert_alpha()
            w, h = img.get_size()
            escala = lado_max / max(1, max(w, h))
            return pygame.transform.smoothscale(img, (max(1, int(w * escala)), max(1, int(h * escala))))
        except (pygame.error, FileNotFoundError):
            return None

    # [BLOQUE - METODOS E IF]
    # Carga un efecto de sonido de forma segura si existe el archivo.
    def _cargar_sonido(self, ruta, volumen=0.85):
        if not ruta:
            return None
        try:
            snd = pygame.mixer.Sound(ruta)
            snd.set_volume(volumen)
            return snd
        except (pygame.error, FileNotFoundError):
            return None

    # [BLOQUE - METODOS E IF/ELSE]
    # Detiene la música actual y reproduce el audio de victoria o derrota.
    def _reproducir_resultado_final(self, gano):
        pygame.mixer.music.stop()
        pygame.mixer.stop()
        snd = self._cargar_sonido(Constantes.RUTAS_SONIDOS.get("ganar" if gano else "perder", ""), volumen=0.95)
        if snd is not None:
            snd.play()

    # [BLOQUE - METODOS E IF]
    # Reinicia la pista musical de un minijuego tras reintentar o jugar otra ronda.
    def _reanudar_musica_juego(self, clave_musica):
        ruta = Constantes.RUTAS_SONIDOS.get(clave_musica, "")
        if not ruta:
            return
        try:
            pygame.mixer.music.load(ruta)
            pygame.mixer.music.set_volume(0.45)
            pygame.mixer.music.play(-1)
        except (pygame.error, FileNotFoundError):
            pass

    # [BLOQUE - METODOS Y BOOLEANOS]
    # Abre el menú de la Zona de Juegos y cambia la música ambiental.
    def abrir_menu(self, func_musica, ruta_menu_juegos):
        self.menu_activo = True
        func_musica(ruta_menu_juegos, volumen=0.45)

    # [BLOQUE - METODOS, BOOLEANOS E IF/ELSE]
    # Cierra el menú de minijuegos y restaura la música si la luz está encendida.
    def cerrar_menu(self, func_musica, ruta_musica_normal, luz_encendida):
        self.menu_activo = False
        if luz_encendida:
            func_musica(ruta_musica_normal, volumen=0.4)
        else:
            pygame.mixer.music.stop()

    # [BLOQUE - METODOS]
    # Ajusta un sprite dentro de un ancho y alto máximos sin deformarlo.
    def _escalar_a_caja(self, surf, max_w, max_h):
        w, h = surf.get_size()
        escala = min(max_w / max(1, w), max_h / max(1, h))
        return pygame.transform.smoothscale(surf, (max(1, int(w * escala)), max(1, int(h * escala))))

    # [BLOQUE - METODOS]
    # Crea el lienzo lógico y los parámetros de escalado centrados para pantalla completa.
    def _preparar_lienzo(self, w, h, esc_w, esc_h):
        escala = min(w / esc_w, h / esc_h)
        off_x = (w - int(esc_w * escala)) // 2
        off_y = (h - int(esc_h * escala)) // 2
        return pygame.Surface((esc_w, esc_h)), escala, off_x, off_y

    # [BLOQUE - METODOS]
    # Presenta el lienzo escalado en la ventana y avanza el reloj a 60 FPS.
    def _presentar_lienzo(self, pantalla, lienzo, escala, off_x, off_y, reloj):
        pantalla.fill((12, 16, 28))
        pantalla.blit(pygame.transform.smoothscale(lienzo, (int(lienzo.get_width() * escala), int(lienzo.get_height() * escala))), (off_x, off_y))
        pygame.display.flip()
        reloj.tick(60)

    # [BLOQUE - METODOS, CICLO FOR E IF]
    # Dibuja Piedra, Papel y Tijera en círculo dentro de la tarjeta del minijuego.
    def _dibujar_portada_ppt_circulo(self, ventana, centro_x, centro_y):
        partes = [self.img_ppt_piedra, self.img_ppt_papel, self.img_ppt_tijera]
        for idx, sp in enumerate(partes):
            ang = math.radians(-90 + idx * 120)
            px = centro_x + int(math.cos(ang) * 38)
            py = centro_y + int(math.sin(ang) * 38)
            if sp is not None:
                pe = self._escalar_a_caja(sp, 54, 54)
                ventana.blit(pe, pe.get_rect(center=(px, py)))

    # [BLOQUE - METODOS, CICLO FOR E IF/ELIF]
    # Dibuja las 4 tarjetas de minijuegos, energía/diversión y el botón Salir.
    def dibujar_menu(self, ventana, jugador, fuente_tit, fuente_ui, ahora_ms):
        velo_blanco = pygame.Surface((self.ancho_ventana, self.alto_ventana), pygame.SRCALPHA)
        velo_blanco.fill((255, 255, 255, 205))
        ventana.blit(velo_blanco, (0, 0))

        txt_tit = fuente_tit.render("ZONA DE JUEGOS", True, (28, 34, 48))
        ventana.blit(txt_tit, txt_tit.get_rect(center=(self.ancho_ventana // 2, 92)))

        txt_est = fuente_ui.render(
            f"Energia: {int(jugador.valores.get('energia', 0))}%   |   Diversion: {int(jugador.valores.get('diversion', 0))}%",
            True, (55, 65, 85),
        )
        ventana.blit(txt_est, txt_est.get_rect(center=(self.ancho_ventana // 2, 134)))

        tarjetas = [
            (self.btn_lluvia, "Lluvia de Monedas", (235, 245, 255), self.img_portada_lluvia, False),
            (self.btn_salto, "Salto Infinito", (235, 250, 240), self.img_portada_salto, False),
            (self.btn_ppt, "Piedra, Papel o Tijera", (245, 238, 255), None, True),
            (self.btn_memo, "Memorama", (255, 244, 228), self.img_portada_memo, False),
        ]
        for rect_c, nombre_j, col_c, portada, es_circulo_ppt in tarjetas:
            pygame.draw.rect(ventana, col_c, rect_c, border_radius=14)
            pygame.draw.rect(ventana, (70, 85, 110), rect_c, width=2, border_radius=14)

            if es_circulo_ppt:
                self._dibujar_portada_ppt_circulo(ventana, rect_c.centerx, rect_c.y + 78)
            elif portada is not None:
                port_esc = self._escalar_a_caja(portada, 152, 122)
                ventana.blit(port_esc, port_esc.get_rect(center=(rect_c.centerx, rect_c.y + 78)))

            txt_n = fuente_ui.render(nombre_j, True, (25, 30, 42))
            ventana.blit(txt_n, txt_n.get_rect(center=(rect_c.centerx, rect_c.bottom - 24)))

        pygame.draw.rect(ventana, (195, 55, 55), self.btn_volver_sala, border_radius=10)
        pygame.draw.rect(ventana, (35, 35, 45), self.btn_volver_sala, width=2, border_radius=10)
        txt_s = fuente_ui.render("Salir al Menu", True, Constantes.BLANCO)
        ventana.blit(txt_s, txt_s.get_rect(center=self.btn_volver_sala.center))

        if ahora_ms < self.mensaje_cansado_hasta_ms:
            caja_aviso = pygame.Rect(self.ancho_ventana // 2 - 150, 624, 300, 40)
            pygame.draw.rect(ventana, (165, 32, 32), caja_aviso, border_radius=8)
            txt_a = fuente_ui.render("El bisonte esta cansado", True, Constantes.BLANCO)
            ventana.blit(txt_a, txt_a.get_rect(center=caja_aviso.center))

    # [BLOQUE - METODOS, IF/ELIF, SWITCH (MATCH-CASE) Y BOOLEANOS]
    # Atiende clics del menú, valida energía mínima (20%) y aplica recompensas/costos.
    def manejar_evento_menu(self, evento, jugador, reloj, fuente_tit, fuente_ui, func_musica, ruta_musica_normal, ahora_ms):
        if evento.type == pygame.QUIT:
            return "SALIR"
        if evento.type == pygame.KEYDOWN and evento.key == pygame.K_ESCAPE:
            self.cerrar_menu(func_musica, ruta_musica_normal, jugador.luz_encendida)
            return "CERRADO"

        if evento.type == pygame.MOUSEBUTTONDOWN and evento.button == 1:
            pos = evento.pos
            if self.btn_volver_sala.collidepoint(pos):
                self.cerrar_menu(func_musica, ruta_musica_normal, jugador.luz_encendida)
                return "CERRADO"

            juego_elegido = None
            if self.btn_lluvia.collidepoint(pos):
                juego_elegido = "lluvia"
            elif self.btn_salto.collidepoint(pos):
                juego_elegido = "salto"
            elif self.btn_ppt.collidepoint(pos):
                juego_elegido = "ppt"
            elif self.btn_memo.collidepoint(pos):
                juego_elegido = "memo"

            if juego_elegido is not None:
                if jugador.valores.get("energia", 0) < 20.0:
                    self.mensaje_cansado_hasta_ms = ahora_ms + 2600
                    return "CANSADO"

                snd_btn = self._cargar_sonido(Constantes.RUTAS_SONIDOS["boton_juego"], volumen=0.85)
                if snd_btn is not None:
                    snd_btn.play()

                gan_mon, gan_div, gasto_ene = self._ejecutar_en_pantalla_completa(
                    reloj, fuente_tit, fuente_ui, juego_elegido, func_musica
                )
                jugador.monedas += gan_mon
                jugador.valores["diversion"] = min(100.0, jugador.valores.get("diversion", 0) + gan_div)
                jugador.valores["energia"] = max(0.0, jugador.valores.get("energia", 0) - gasto_ene)
                func_musica(Constantes.RUTAS_SONIDOS["menu_juegos"], volumen=0.45)

        return "CONTINUAR"

    # [BLOQUE - METODOS Y SWITCH (MATCH-CASE)]
    # Cambia a pantalla completa, ejecuta el minijuego elegido y restaura 610x800.
    def _ejecutar_en_pantalla_completa(self, reloj, fuente_tit, fuente_ui, tipo_juego, func_musica):
        info = pygame.display.Info()
        w_fs = info.current_w if info.current_w > 0 else Constantes.ANCHO
        h_fs = info.current_h if info.current_h > 0 else Constantes.ALTO
        pantalla_fs = pygame.display.set_mode((w_fs, h_fs), pygame.FULLSCREEN)

        match tipo_juego:
            case "lluvia":
                func_musica(Constantes.RUTAS_SONIDOS["juego_sky"], volumen=0.45)
                resultado = self._juego_lluvia_monedas(pantalla_fs, w_fs, h_fs, reloj, fuente_tit, fuente_ui)
            case "salto":
                func_musica(Constantes.RUTAS_SONIDOS["juego_jumping"], volumen=0.45)
                resultado = self._juego_salto_infinito(pantalla_fs, w_fs, h_fs, reloj, fuente_tit, fuente_ui)
            case "ppt":
                func_musica(Constantes.RUTAS_SONIDOS["juego_clasic"], volumen=0.45)
                resultado = self._juego_ppt(pantalla_fs, w_fs, h_fs, reloj, fuente_tit, fuente_ui)
            case _:
                func_musica(Constantes.RUTAS_SONIDOS["juego_memo"], volumen=0.45)
                resultado = self._juego_memorama(pantalla_fs, w_fs, h_fs, reloj, fuente_tit, fuente_ui)

        pygame.display.set_mode((Constantes.ANCHO, Constantes.ALTO))
        pygame.display.set_caption("Bizonte Amigo")
        return resultado

    # [BLOQUE - METODOS, CICLO WHILE E IF]
    # Muestra la pantalla de derrota y permite reintentar o regresar al menú.
    def _pantalla_derrota(self, pantalla, w, h, reloj, fuente_tit, fuente_ui, motivo):
        btn_reintentar = pygame.Rect(w // 2 - 190, h // 2 + 25, 175, 52)
        btn_menu = pygame.Rect(w // 2 + 15, h // 2 + 25, 175, 52)

        while True:
            for evento in pygame.event.get():
                if evento.type == pygame.QUIT or (evento.type == pygame.KEYDOWN and evento.key == pygame.K_ESCAPE):
                    return "MENU"
                if evento.type == pygame.MOUSEBUTTONDOWN and evento.button == 1:
                    if btn_reintentar.collidepoint(evento.pos):
                        return "REINTENTAR"
                    if btn_menu.collidepoint(evento.pos):
                        return "MENU"

            pantalla.fill((22, 18, 24))
            txt_d = fuente_tit.render("PERDISTE", True, (255, 85, 85))
            pantalla.blit(txt_d, txt_d.get_rect(center=(w // 2, h // 2 - 65)))
            txt_m = fuente_ui.render(motivo, True, Constantes.BLANCO)
            pantalla.blit(txt_m, txt_m.get_rect(center=(w // 2, h // 2 - 22)))

            pygame.draw.rect(pantalla, (55, 175, 85), btn_reintentar, border_radius=10)
            pygame.draw.rect(pantalla, Constantes.BLANCO, btn_reintentar, width=2, border_radius=10)
            txt_r = fuente_ui.render("Volver a Intentar", True, Constantes.BLANCO)
            pantalla.blit(txt_r, txt_r.get_rect(center=btn_reintentar.center))

            pygame.draw.rect(pantalla, (75, 115, 195), btn_menu, border_radius=10)
            pygame.draw.rect(pantalla, Constantes.BLANCO, btn_menu, width=2, border_radius=10)
            txt_mn = fuente_ui.render("Menu de Juegos", True, Constantes.BLANCO)
            pantalla.blit(txt_mn, txt_mn.get_rect(center=btn_menu.center))

            pygame.display.flip()
            reloj.tick(60)

    # [BLOQUE - METODOS Y CICLO FOR]
    # Dibuja el cielo, nubes y suelo de los minijuegos de acción.
    def _dibujar_fondo_paisaje(self, lienzo, w, h):
        lienzo.fill((115, 195, 250))
        for nx, ny in ((65, 85), (240, 125), (330, 68)):
            pygame.draw.circle(lienzo, (245, 250, 255), (nx, ny), 20)
            pygame.draw.circle(lienzo, (245, 250, 255), (nx + 18, ny + 4), 16)
            pygame.draw.circle(lienzo, (245, 250, 255), (nx - 18, ny + 4), 16)
        pygame.draw.rect(lienzo, (75, 185, 70), (0, h - 58, w, 58))
        pygame.draw.rect(lienzo, (52, 148, 50), (0, h - 58, w, 8))

    # [BLOQUE - METODOS E IF/ELSE]
    # Dibuja el sprite del bizonte ajustado a su rectángulo.
    def _dibujar_bisonte_en_rect(self, lienzo, rect_jug):
        if self.img_bisonte is not None:
            spr = self._escalar_a_caja(self.img_bisonte, rect_jug.width, rect_jug.height)
            lienzo.blit(spr, spr.get_rect(center=rect_jug.center))
        else:
            pygame.draw.rect(lienzo, (150, 85, 40), rect_jug, border_radius=8)

    # [BLOQUE - METODOS E IF/ELSE]
    # Dibuja una moneda ajustada a su rectángulo.
    def _dibujar_moneda_en_rect(self, lienzo, rect_mon):
        if self.img_moneda is not None:
            spr = self._escalar_a_caja(self.img_moneda, rect_mon.width, rect_mon.height)
            lienzo.blit(spr, spr.get_rect(center=rect_mon.center))
        else:
            pygame.draw.circle(lienzo, Constantes.DORADO, rect_mon.center, rect_mon.width // 2)

    # [BLOQUE - METODOS, CICLOS WHILE/FOR CON BREAK, IF Y BOOLEANOS]
    # Minijuego 1: Atrapa las monedas que caen; pierdes si caen más de 5.
    def _juego_lluvia_monedas(self, pantalla, w, h, reloj, fuente_tit, fuente_ui):
        esc_w, esc_h = 400, 600
        lienzo, escala, off_x, off_y = self._preparar_lienzo(w, h, esc_w, esc_h)

        while True:
            jugador_rect = pygame.Rect(170, 502, 62, 62)
            monedas, puntos, perdidas, activo = [], 0, 0, True

            while activo:
                for evento in pygame.event.get():
                    if evento.type == pygame.QUIT:
                        return puntos, min(18, puntos), 18
                    if evento.type == pygame.KEYDOWN and evento.key == pygame.K_ESCAPE:
                        return puntos, min(18, max(3, puntos)), 18

                teclas = pygame.key.get_pressed()
                if teclas[pygame.K_LEFT] and jugador_rect.left > 0:
                    jugador_rect.x -= 6
                if teclas[pygame.K_RIGHT] and jugador_rect.right < esc_w:
                    jugador_rect.x += 6

                if random.randint(1, 32) == 1:
                    vel = random.uniform(5.6, 6.8) if random.randint(1, 6) == 1 else random.uniform(1.8, 2.7)
                    monedas.append({"rect": pygame.Rect(random.randint(10, esc_w - 64), 0, 54, 54), "vel": vel})

                for m in monedas[:]:
                    m["rect"].y += int(max(1, round(m["vel"])))
                    if jugador_rect.colliderect(m["rect"]):
                        puntos += 1
                        monedas.remove(m)
                    elif m["rect"].top > esc_h - 54:
                        monedas.remove(m)
                        perdidas += 1
                        if perdidas > 5:
                            self._reproducir_resultado_final(False)
                            if self._pantalla_derrota(pantalla, w, h, reloj, fuente_tit, fuente_ui, "Se cayeron mas de 5 monedas.") == "REINTENTAR":
                                self._reanudar_musica_juego("juego_sky")
                                activo = False
                                break
                            return 0, 2, 12

                if not activo:
                    break

                self._dibujar_fondo_paisaje(lienzo, esc_w, esc_h)
                for m in monedas:
                    self._dibujar_moneda_en_rect(lienzo, m["rect"])
                self._dibujar_bisonte_en_rect(lienzo, jugador_rect)

                lienzo.blit(fuente_tit.render(f"Monedas: {puntos}", True, Constantes.BLANCO), (10, 10))
                lienzo.blit(fuente_ui.render(f"Caidas: {perdidas}/5", True, (255, 220, 120)), (10, 42))
                lienzo.blit(fuente_ui.render("ESC para salir", True, Constantes.BLANCO), (10, 66))

                self._presentar_lienzo(pantalla, lienzo, escala, off_x, off_y, reloj)

    # [BLOQUE - METODOS, CICLO FOR E IF]
    # Calcula una posición válida para la siguiente plataforma sin superposiciones.
    def _generar_coords_plataforma(self, esc_w, ultimo_x, y_ref, dy_min=64, dy_max=84):
        nueva_y = y_ref - random.randint(dy_min, dy_max)
        for _ in range(8):
            paso_x = random.randint(-125, 125)
            if abs(paso_x) < 28:
                paso_x = 42 if paso_x >= 0 else -42
            candidato_x = max(14, min(esc_w - 118, ultimo_x + paso_x))
            if abs(candidato_x - ultimo_x) >= 24:
                return candidato_x, nueva_y
        alterno_x = 220 if ultimo_x < 140 else 65
        return max(14, min(esc_w - 118, alterno_x)), nueva_y

    # [BLOQUE - METODOS E IF/ELIF]
    # Elige si la plataforma es normal, de un solo salto o solo contorno.
    def _sortear_tipo_plataforma(self, ultimo_tipo, racha_uno_salto):
        if ultimo_tipo == "contorno" or racha_uno_salto >= 2:
            return "normal"
        r = random.random()
        if r < 0.07:
            return "contorno"
        if r < 0.30:
            return "uno_salto"
        return "normal"

    # [BLOQUE - METODOS, CICLOS WHILE/FOR CON BREAK E IF/ELIF/ELSE]
    # Minijuego 2: Salta entre plataformas infinitas para sumar monedas.
    def _juego_salto_infinito(self, pantalla, w, h, reloj, fuente_tit, fuente_ui):
        esc_w, esc_h = 400, 600
        lienzo, escala, off_x, off_y = self._preparar_lienzo(w, h, esc_w, esc_h)

        while True:
            jugador_rect = pygame.Rect(176, 440, 48, 48)
            vel_y = 0.0
            plataformas = [{"rect": pygame.Rect(148, 520, 104, 16), "tipo": "normal"}]
            monedas, puntos, ultimo_x, y_mas_alta, ultimo_tipo, racha_uno_salto, activo = [], 0, 148, 520, "normal", 0, True

            for _ in range(7):
                x, y = self._generar_coords_plataforma(esc_w, ultimo_x, y_mas_alta)
                ultimo_x, y_mas_alta = x, y
                tipo_p = self._sortear_tipo_plataforma(ultimo_tipo, racha_uno_salto)
                ultimo_tipo = tipo_p
                racha_uno_salto = (racha_uno_salto + 1) if tipo_p == "uno_salto" else 0
                plataformas.append({"rect": pygame.Rect(x, y, 104, 16), "tipo": tipo_p})
                if tipo_p != "contorno":
                    monedas.append(pygame.Rect(x + 25, y - 56, 54, 54))

            while activo:
                for evento in pygame.event.get():
                    if evento.type == pygame.QUIT:
                        return puntos, min(18, puntos), 18
                    if evento.type == pygame.KEYDOWN and evento.key == pygame.K_ESCAPE:
                        return puntos, min(18, max(3, puntos)), 18

                teclas = pygame.key.get_pressed()
                if teclas[pygame.K_LEFT]:
                    jugador_rect.x -= 5
                if teclas[pygame.K_RIGHT]:
                    jugador_rect.x += 5

                if jugador_rect.right < 0:
                    jugador_rect.left = esc_w
                elif jugador_rect.left > esc_w:
                    jugador_rect.right = 0

                vel_y += 0.4
                jugador_rect.y += int(vel_y)

                if vel_y > 0:
                    for p in plataformas[:]:
                        if p["tipo"] != "contorno" and jugador_rect.colliderect(p["rect"]) and jugador_rect.bottom <= p["rect"].bottom + 8:
                            vel_y = -11.4
                            if p["tipo"] == "uno_salto":
                                plataformas.remove(p)
                            break

                if jugador_rect.top < 250:
                    desplazamiento = 250 - jugador_rect.top
                    jugador_rect.top = 250
                    y_mas_alta += desplazamiento
                    for p in plataformas[:]:
                        p["rect"].y += desplazamiento
                        if p["rect"].top > esc_h:
                            plataformas.remove(p)
                    for m in monedas[:]:
                        m.y += desplazamiento
                        if m.top > esc_h:
                            monedas.remove(m)
                    while y_mas_alta > -20:
                        x, y = self._generar_coords_plataforma(esc_w, ultimo_x, y_mas_alta)
                        ultimo_x, y_mas_alta = x, y
                        tipo_p = self._sortear_tipo_plataforma(ultimo_tipo, racha_uno_salto)
                        ultimo_tipo = tipo_p
                        racha_uno_salto = (racha_uno_salto + 1) if tipo_p == "uno_salto" else 0
                        plataformas.append({"rect": pygame.Rect(x, y, 104, 16), "tipo": tipo_p})
                        if tipo_p != "contorno":
                            monedas.append(pygame.Rect(x + 25, y - 56, 54, 54))

                for m in monedas[:]:
                    if jugador_rect.colliderect(m):
                        puntos += 1
                        monedas.remove(m)

                if jugador_rect.top > esc_h:
                    self._reproducir_resultado_final(False)
                    if self._pantalla_derrota(pantalla, w, h, reloj, fuente_tit, fuente_ui, "Caiste al vacio.") == "REINTENTAR":
                        self._reanudar_musica_juego("juego_jumping")
                        activo = False
                        break
                    return 0, 2, 12

                if not activo:
                    break

                self._dibujar_fondo_paisaje(lienzo, esc_w, esc_h)

                for p in plataformas:
                    r_p = p["rect"]
                    if p["tipo"] == "contorno":
                        pygame.draw.rect(lienzo, (245, 245, 245), r_p, width=2, border_radius=5)
                    elif p["tipo"] == "uno_salto":
                        pygame.draw.rect(lienzo, (225, 130, 45), r_p, border_radius=5)
                        pygame.draw.rect(lienzo, Constantes.BLANCO, r_p, width=1, border_radius=5)
                    else:
                        pygame.draw.rect(lienzo, (60, 155, 58), r_p, border_radius=5)

                for m in monedas:
                    self._dibujar_moneda_en_rect(lienzo, m)
                self._dibujar_bisonte_en_rect(lienzo, jugador_rect)

                lienzo.blit(fuente_tit.render(f"Monedas: {puntos}", True, Constantes.BLANCO), (10, 10))
                lienzo.blit(fuente_ui.render("ESC para salir", True, Constantes.BLANCO), (10, 44))

                self._presentar_lienzo(pantalla, lienzo, escala, off_x, off_y, reloj)

    # [BLOQUE - METODOS, CICLOS WHILE/FOR, SWITCH (MATCH-CASE) E IF/ELIF/ELSE]
    # Minijuego 3: Piedra, Papel o Tijera en modo 1 jugador contra el NPC.
    def _juego_ppt(self, pantalla, w, h, reloj, fuente_tit, fuente_ui):
        esc_w, esc_h = 560, 660
        lienzo, escala, off_x, off_y = self._preparar_lienzo(w, h, esc_w, esc_h)

        opciones = ["Piedra", "Papel", "Tijera"]
        imgs_opc = {"Piedra": self.img_ppt_piedra, "Papel": self.img_ppt_papel, "Tijera": self.img_ppt_tijera}
        jug_sel = npc_sel = None
        estado_ronda = "ELIGE"
        inicio_suspenso = fin_revelado = monedas_ganadas = 0
        texto_ganador = ganador_actual = ""

        while True:
            ahora = pygame.time.get_ticks()
            for evento in pygame.event.get():
                if evento.type == pygame.QUIT:
                    return monedas_ganadas, min(18, max(3, monedas_ganadas)), 14
                if evento.type == pygame.KEYDOWN:
                    if evento.key == pygame.K_ESCAPE:
                        return monedas_ganadas, min(18, max(3, monedas_ganadas)), 14
                    if estado_ronda == "ELIGE":
                        teclas_jug = {pygame.K_1: "Piedra", pygame.K_2: "Papel", pygame.K_3: "Tijera"}
                        if evento.key in teclas_jug:
                            jug_sel = teclas_jug[evento.key]
                            npc_sel = random.choice(opciones)
                            estado_ronda = "SUSPENSO"
                            inicio_suspenso = ahora
                    elif estado_ronda == "RESULTADO" and evento.key == pygame.K_SPACE:
                        self._reanudar_musica_juego("juego_clasic")
                        jug_sel = npc_sel = None
                        texto_ganador = ganador_actual = ""
                        estado_ronda = "ELIGE"

            if estado_ronda == "SUSPENSO" and (ahora - inicio_suspenso >= 3000):
                estado_ronda = "REVELADO"
                fin_revelado = ahora + 1000
            elif estado_ronda == "REVELADO" and (ahora >= fin_revelado):
                if jug_sel == npc_sel:
                    ganador_actual, texto_ganador = "EMPATE", "EMPATE! [ESPACIO para otra ronda]"
                elif (jug_sel == "Piedra" and npc_sel == "Tijera") or (jug_sel == "Papel" and npc_sel == "Piedra") or (jug_sel == "Tijera" and npc_sel == "Papel"):
                    ganador_actual = "JUGADOR"
                    monedas_ganadas += 2
                    texto_ganador = "GANASTE (+2 monedas)! [ESPACIO]"
                    self._reproducir_resultado_final(True)
                else:
                    ganador_actual = "NPC"
                    texto_ganador = "GANO NPC (Sin monedas)! [ESPACIO]"
                    self._reproducir_resultado_final(False)
                estado_ronda = "RESULTADO"

            lienzo.fill((30, 30, 40))
            lienzo.blit(fuente_tit.render(f"Monedas: {monedas_ganadas}", True, Constantes.DORADO), (14, 12))
            lienzo.blit(fuente_ui.render("Modo: 1P vs NPC", True, (220, 235, 255)), (215, 16))
            lienzo.blit(fuente_ui.render("ESC salir", True, (215, 215, 225)), (esc_w - 95, 16))

            for caja, img_c, etq_c, y_etq in (
                (pygame.Rect(24, 58, 84, 84), self.img_ppt_npc, "NPC", 146),
                (pygame.Rect(24, esc_h - 144, 84, 84), self.img_bisonte, "JUGADOR", esc_h - 54),
            ):
                pygame.draw.rect(lienzo, (52, 56, 74), caja, border_radius=8)
                pygame.draw.rect(lienzo, Constantes.BLANCO, caja, width=2, border_radius=8)
                if img_c is not None:
                    c_esc = self._escalar_a_caja(img_c, 74, 74)
                    lienzo.blit(c_esc, c_esc.get_rect(center=caja.center))
                lienzo.blit(fuente_ui.render(etq_c, True, Constantes.BLANCO), (24, y_etq))

            for idx, op in enumerate(opciones):
                cx = 175 + idx * 106
                r_arr = pygame.Rect(cx, 76, 88, 88)
                r_abj = pygame.Rect(cx, esc_h - 166, 88, 88)
                pygame.draw.rect(lienzo, (255, 215, 70) if (estado_ronda in ("REVELADO", "RESULTADO") and npc_sel == op) else (58, 62, 82), r_arr, border_radius=10)
                pygame.draw.rect(lienzo, Constantes.BLANCO, r_arr, width=2, border_radius=10)
                pygame.draw.rect(lienzo, (110, 210, 255) if jug_sel == op else (58, 62, 82), r_abj, border_radius=10)
                pygame.draw.rect(lienzo, Constantes.BLANCO, r_abj, width=2, border_radius=10)

                img_op = imgs_opc.get(op)
                if img_op is not None:
                    op_esc = self._escalar_a_caja(img_op, 72, 72)
                    lienzo.blit(op_esc, op_esc.get_rect(center=r_arr.center))
                    if estado_ronda != "SUSPENSO":
                        lienzo.blit(op_esc, op_esc.get_rect(center=r_abj.center))

            match estado_ronda:
                case "SUSPENSO":
                    frases = ["PIEDRA...", "PAPEL...", "O TIJERAS!"]
                    lbl_s = pygame.font.SysFont("arial", 30, bold=True).render(frases[min(2, int((ahora - inicio_suspenso) // 1000))], True, (255, 225, 95))
                    lienzo.blit(lbl_s, lbl_s.get_rect(center=(esc_w // 2, esc_h // 2)))
                case "REVELADO":
                    txt_rev = fuente_tit.render(f"NPC: {npc_sel}  vs  Jugador: {jug_sel}", True, (255, 235, 130))
                    lienzo.blit(txt_rev, txt_rev.get_rect(center=(esc_w // 2, esc_h // 2)))
                case "RESULTADO":
                    cuadro_gan = pygame.Rect(110, 252, 340, 148)
                    pygame.draw.rect(lienzo, (26, 30, 46), cuadro_gan, border_radius=12)
                    pygame.draw.rect(lienzo, (255, 215, 70), cuadro_gan, width=3, border_radius=12)
                    foto_gan = self.img_bisonte if ganador_actual == "JUGADOR" else (self.img_ppt_npc if ganador_actual == "NPC" else None)
                    if foto_gan is not None:
                        fg = self._escalar_a_caja(foto_gan, 62, 62)
                        lienzo.blit(fg, fg.get_rect(center=(cuadro_gan.x + 52, cuadro_gan.centery - 10)))
                    lbl_g = fuente_ui.render(texto_ganador, True, (130, 255, 155))
                    lienzo.blit(lbl_g, lbl_g.get_rect(midleft=(cuadro_gan.x + 95, cuadro_gan.centery - 10)))
                    lbl_c = fuente_ui.render("ESPACIO para continuar", True, Constantes.BLANCO)
                    lienzo.blit(lbl_c, lbl_c.get_rect(center=(cuadro_gan.centerx, cuadro_gan.bottom - 22)))
                case _:
                    lbl_j1 = fuente_ui.render("Elige: [1] Piedra  [2] Papel  [3] Tijera", True, Constantes.BLANCO)
                    lienzo.blit(lbl_j1, lbl_j1.get_rect(center=(esc_w // 2, esc_h // 2)))

            self._presentar_lienzo(pantalla, lienzo, escala, off_x, off_y, reloj)

    # [BLOQUE - METODOS, MATRIZ 4x4, CICLOS WHILE/FOR CON BREAK, IF/ELSE Y BOOLEANOS]
    # Minijuego 4: Memorama con matriz bidimensional de 4 filas por 4 columnas.
    def _juego_memorama(self, pantalla, w, h, reloj, fuente_tit, fuente_ui):
        esc_w, esc_h = 520, 640
        lienzo, escala, off_x, off_y = self._preparar_lienzo(w, h, esc_w, esc_h)

        candidatos_rutas = [
            Constantes.IMAGEN_BISONTE_NORMAL, Constantes.IMAGEN_MONEDA, Constantes.IMAGEN_JABON,
            Constantes.IMAGEN_PPT_PIEDRA, Constantes.IMAGEN_PPT_PAPEL, Constantes.IMAGEN_PPT_TIJERA,
        ]
        for item in Constantes.CATALOGO_ALIMENTOS + Constantes.CATALOGO_POCIONES:
            r = item.get("imagen", "")
            if r and r not in candidatos_rutas:
                candidatos_rutas.append(r)

        random.shuffle(candidatos_rutas)
        sprites_pares = []
        for r in candidatos_rutas[:8]:
            sp = self._cargar_sprite(r, 70)
            sprites_pares.extend([sp, sp])
        random.shuffle(sprites_pares)

        cols, filas, cw, ch, gx, gy = 4, 4, 104, 108, 14, 14
        ox_grid = (esc_w - (cols * cw + (cols - 1) * gx)) // 2
        oy_grid = 86

        # Matriz 4x4: tablero[fila][columna]
        tablero = []
        idx_sp = 0
        for f in range(filas):
            fila_cartas = []
            for c in range(cols):
                fila_cartas.append({
                    "rect": pygame.Rect(ox_grid + c * (cw + gx), oy_grid + f * (ch + gy), cw, ch),
                    "sprite": sprites_pares[idx_sp],
                    "descubierta": False,
                    "resuelta": False,
                })
                idx_sp += 1
            tablero.append(fila_cartas)

        seleccionadas, ocultar_en_ms, puntos = [], 0, 0

        while True:
            ahora = pygame.time.get_ticks()
            if ocultar_en_ms > 0 and ahora >= ocultar_en_ms:
                for f_sel, c_sel in seleccionadas:
                    if not tablero[f_sel][c_sel]["resuelta"]:
                        tablero[f_sel][c_sel]["descubierta"] = False
                seleccionadas, ocultar_en_ms = [], 0

            for evento in pygame.event.get():
                if evento.type == pygame.QUIT:
                    return puntos, min(18, max(3, puntos)), 16
                if evento.type == pygame.KEYDOWN and evento.key == pygame.K_ESCAPE:
                    return puntos, min(18, max(3, puntos)), 16
                if evento.type == pygame.MOUSEBUTTONDOWN and evento.button == 1 and ocultar_en_ms == 0:
                    mx = int((evento.pos[0] - off_x) / escala)
                    my = int((evento.pos[1] - off_y) / escala)
                    for f in range(filas):
                        for c in range(cols):
                            ct = tablero[f][c]
                            if ct["rect"].collidepoint((mx, my)) and (not ct["descubierta"]) and (not ct["resuelta"]):
                                ct["descubierta"] = True
                                seleccionadas.append((f, c))
                                if len(seleccionadas) == 2:
                                    (f1, c1), (f2, c2) = seleccionadas[0], seleccionadas[1]
                                    if tablero[f1][c1]["sprite"] is tablero[f2][c2]["sprite"]:
                                        tablero[f1][c1]["resuelta"] = tablero[f2][c2]["resuelta"] = True
                                        puntos += 1
                                        seleccionadas = []
                                        if puntos == 8:
                                            self._reproducir_resultado_final(True)
                                            return puntos + 3, 18, 16
                                    else:
                                        ocultar_en_ms = ahora + 650
                                break

            lienzo.fill((235, 125, 45))
            pygame.draw.circle(lienzo, (255, 255, 255), (75, 42), 28, width=2)
            pygame.draw.circle(lienzo, (255, 255, 255), (esc_w - 65, 55), 36, width=2)
            pygame.draw.line(lienzo, (255, 255, 255), (0, 74), (esc_w, 74), width=2)

            lienzo.blit(fuente_tit.render(f"Pares: {puntos}/8", True, Constantes.BLANCO), (16, 18))
            lienzo.blit(fuente_ui.render("ESC para salir", True, Constantes.BLANCO), (esc_w - 125, 22))

            for f in range(filas):
                for c in range(cols):
                    ct = tablero[f][c]
                    r_c = ct["rect"]
                    if ct["descubierta"] or ct["resuelta"]:
                        pygame.draw.rect(lienzo, Constantes.BLANCO, r_c, border_radius=10)
                        pygame.draw.rect(lienzo, (215, 95, 25), r_c, width=3, border_radius=10)
                        if ct["sprite"] is not None:
                            sp_e = self._escalar_a_caja(ct["sprite"], 72, 72)
                            lienzo.blit(sp_e, sp_e.get_rect(center=r_c.center))
                    else:
                        pygame.draw.rect(lienzo, (255, 255, 255), r_c, border_radius=10)
                        pygame.draw.rect(lienzo, (210, 90, 20), r_c.inflate(-8, -8), border_radius=8)
                        txt_q = fuente_tit.render("?", True, Constantes.BLANCO)
                        lienzo.blit(txt_q, txt_q.get_rect(center=r_c.center))

            self._presentar_lienzo(pantalla, lienzo, escala, off_x, off_y, reloj)