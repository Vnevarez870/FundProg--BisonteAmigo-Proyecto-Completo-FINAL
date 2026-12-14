"""
Maneja el arrastre con el ratón de alimentos,
pociones, jabón y nube/regadera.
"""

import math
import pygame

try:
    from PIL import Image, ImageSequence
    PIL_DISPONIBLE = True
except ImportError:
    PIL_DISPONIBLE = False


class ComidaArrastrable:

    # [BLOQUE - METODOS, BOOLEANOS Y ARREGLO]
    # Guarda posición inicial, rectángulo, estado de arrastre y lista de fotogramas.
    def __init__(self, x, y, ancho, alto):
        self.origen_x = x
        self.origen_y = y
        self.rect = pygame.Rect(x, y, ancho, alto)

        self.arrastrando = False
        self.offset_x = 0
        self.offset_y = 0
        self.imagen_normal = None
        self.frames_arrastrando = []
        self.duracion_frame_ms = 90
        self.ruta_normal = ""
        self.ruta_arrastrando = ""

    # [BLOQUE - METODOS E IF]
    # Escala una superficie proporcionalmente para que quepa en el contenedor.
    def _escalar_proporcional(self, superficie):
        w, h = superficie.get_size()
        if w <= 0 or h <= 0:
            return superficie
        max_w = max(16, self.rect.width - 8)
        max_h = max(16, self.rect.height - 8)
        escala = min(max_w / w, max_h / h)
        return pygame.transform.smoothscale(superficie, (max(1, int(w * escala)), max(1, int(h * escala))))

    # [BLOQUE - METODOS E IF]
    # Carga y escala una imagen estática desde disco.
    def _cargar_escalada(self, ruta_imagen):
        if not ruta_imagen:
            return None
        try:
            img = pygame.image.load(ruta_imagen).convert_alpha()
            return self._escalar_proporcional(img)
        except (pygame.error, FileNotFoundError):
            return None

    # [BLOQUE - METODOS, CICLO FOR E IF]
    # Descompone un GIF en fotogramas o devuelve una imagen única escalada.
    def _cargar_frames_gif(self, ruta_gif):
        if not ruta_gif:
            return []
        if ruta_gif.lower().endswith(".gif") and PIL_DISPONIBLE:
            frames = []
            try:
                with Image.open(ruta_gif) as pil_img:
                    for frame in ImageSequence.Iterator(pil_img):
                        rgba = frame.convert("RGBA")
                        sup = pygame.image.fromstring(rgba.tobytes(), rgba.size, "RGBA").convert_alpha()
                        frames.append(self._escalar_proporcional(sup))
                if frames:
                    return frames
            except Exception:
                pass
        img = self._cargar_escalada(ruta_gif)
        return [img] if img is not None else []

    # [BLOQUE - METODOS E IF/ELSE]
    # Actualiza el sprite en reposo y el sprite/animación durante el arrastre.
    def establecer_imagen(self, ruta_imagen, ruta_arrastrando=""):
        ruta_norm = ruta_imagen or ""
        ruta_drag = ruta_arrastrando or ruta_norm

        if ruta_norm != self.ruta_normal:
            self.ruta_normal = ruta_norm
            self.imagen_normal = self._cargar_escalada(self.ruta_normal)

        if ruta_drag != self.ruta_arrastrando:
            self.ruta_arrastrando = ruta_drag
            if self.ruta_arrastrando == self.ruta_normal:
                self.frames_arrastrando = [self.imagen_normal] if self.imagen_normal is not None else []
            else:
                self.frames_arrastrando = self._cargar_frames_gif(self.ruta_arrastrando)

    # [BLOQUE - METODOS, IF Y BOOLEANOS]
    # Inicia el arrastre si el objeto está disponible y el clic cae en su rectángulo.
    def iniciar_arrastre(self, pos_mouse, disponible=True):
        if not disponible:
            return False
        if self.rect.collidepoint(pos_mouse):
            self.arrastrando = True
            self.offset_x = self.rect.x - pos_mouse[0]
            self.offset_y = self.rect.y - pos_mouse[1]
            return True
        return False

    # [BLOQUE - METODOS E IF]
    # Desplaza el objeto acompañando el movimiento del cursor.
    def actualizar_arrastre(self, pos_mouse):
        if self.arrastrando:
            self.rect.x = pos_mouse[0] + self.offset_x
            self.rect.y = pos_mouse[1] + self.offset_y

    # [BLOQUE - METODOS Y BOOLEANOS]
    # Regresa el objeto a su posición original y detiene el arrastre.
    def volver_al_origen(self):
        self.arrastrando = False
        self.rect.topleft = (self.origen_x, self.origen_y)

    # [BLOQUE - METODOS]
    # Calcula la distancia euclidiana entre el centro del objeto y el del bizonte.
    def esta_cerca_del_bisonte(self, rect_bisonte, distancia_max=34):
        dx = self.rect.centerx - rect_bisonte.centerx
        dy = self.rect.centery - rect_bisonte.centery
        return math.hypot(dx, dy) <= distancia_max

    # [BLOQUE - METODOS, IF/ELIF/ELSE Y BOOLEANOS]
    # Dibuja el objeto (animado si está en arrastre) y su etiqueta de cantidad.
    def dibujar(self, ventana, fuente, nombre_item="", cantidad=None, es_herramienta=False, ahora_ms=0):
        if not es_herramienta and (not nombre_item or cantidad is None or cantidad <= 0):
            return

        if self.arrastrando and len(self.frames_arrastrando) > 0:
            idx_frame = (ahora_ms // self.duracion_frame_ms) % len(self.frames_arrastrando)
            img_activa = self.frames_arrastrando[idx_frame]
        else:
            img_activa = self.imagen_normal

        if img_activa is not None:
            pos_img = img_activa.get_rect(center=self.rect.center)
            ventana.blit(img_activa, pos_img.topleft)
            y_texto = pos_img.bottom + 2
        else:
            txt_fb = fuente.render(nombre_item, True, (255, 255, 255))
            pos_fb = txt_fb.get_rect(center=(self.rect.centerx, self.rect.centery - 8))
            ventana.blit(txt_fb, pos_fb)
            y_texto = pos_fb.bottom + 2

        if not es_herramienta and nombre_item:
            etiqueta = f"{nombre_item} x{cantidad}" if cantidad is not None else nombre_item
            txt_sombra = fuente.render(etiqueta, True, (0, 0, 0))
            txt_etq = fuente.render(etiqueta, True, (255, 255, 255))
            rect_etq = txt_etq.get_rect(midtop=(self.rect.centerx, y_texto))
            ventana.blit(txt_sombra, rect_etq.move(1, 1))
            ventana.blit(txt_etq, rect_etq)