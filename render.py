"""Render Reox Lab «parabolas-animadas» (45,0 s, 1080×1920).

Esqueleto §2.3: gancho (familia morphing), coeficiente a
(abre y voltea), coeficiente b (desliza el vértice), código
breve, coeficiente c (levanta), enjambre final con veredicto
y tarjeta. Logo v2, español, coma decimal, Tocata de Bach
techno (MD5 slug %10=3). Cifras medidas en modelo.py.
"""
import math
import subprocess
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

import modelo

ANCHO, ALTO, FPS, DURACION = 1080, 1920, 30, 45.0
CARBON = (19, 19, 21); VINO = (128, 0, 30); DORADO = (204, 167, 87)
BLANCO = (245, 242, 238); GRIS = (175, 170, 162); PANEL = (30, 28, 34)
CIAN = (110, 210, 220); ROSA = (240, 140, 170); VERDE = (130, 220, 160)
VINO_CLARO = (215, 80, 110)
COLORES = [DORADO, CIAN, ROSA, VERDE, VINO_CLARO]
RAIZ = Path(__file__).resolve().parent
SALIDA = RAIZ / "parabolas-animadas-9x16-v100.mp4"
PORTADA = RAIZ / "parabolas-animadas-portada.png"
MUSICA = Path.home() / "musica-clasica-sintetizada/techno/bach-tocata-techno-45s.mp3"
RES = modelo.resumen()
# Panel de la gráfica y escala: origen (540, 1020) px, 95 px/m.
PANEL_XY = (44, 500, 1036, 1460)
ORIGEN = (540, 1020)
ESCALA = 95.0
_cache = {}


def fuente(tam, peso="Bold"):
    """Montserrat del tamaño/peso pedidos, con caché.

    Parámetros: tam px y peso. Devuelve ImageFont reutilizable.
    """
    clave = (tam, peso)
    if clave not in _cache:
        ruta = Path.home() / ".fonts" / "Montserrat-Variable.ttf"
        if not ruta.exists():
            ruta = Path("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf")
        f = ImageFont.truetype(str(ruta), tam)
        try:
            f.set_variation_by_name(peso)
        except Exception:
            pass
        _cache[clave] = f
    return _cache[clave]


def coma(valor, decimales=2):
    """Formatea con coma decimal y menos tipográfico.

    Parámetros: valor y decimales. Devuelve texto, p. ej. «−4,00».
    """
    return f"{valor:.{decimales}f}".replace(".", ",").replace("-", "−")


def texto(d, xy, cadena, tam, color=BLANCO, peso="Bold", ancla="ma"):
    """Escribe una línea con fuente de marca.

    Parámetros: dibujo, posición, cadena, tamaño, color, peso y
    ancla PIL. Sin retorno.
    """
    d.text(xy, cadena, font=fuente(tam, peso), anchor=ancla, fill=color)


def cargar_logo(tam=112):
    """Logo v2 circuito dorado recortado en círculo.

    Parámetros: lado px. Devuelve RGBA; sin archivo, nodo dorado.
    """
    ruta = RAIZ / "assets" / "logo-v2.png"
    salida = Image.new("RGBA", (tam, tam), (0, 0, 0, 0))
    if ruta.exists():
        logo = Image.open(ruta).convert("RGB").resize((tam, tam))
        mascara = Image.new("L", (tam, tam), 0)
        ImageDraw.Draw(mascara).ellipse([2, 2, tam - 2, tam - 2], fill=255)
        salida.paste(logo, (0, 0), mascara)
        return salida
    d = ImageDraw.Draw(salida)
    d.ellipse([4, 4, tam - 4, tam - 4], outline=DORADO, width=8)
    return salida


LOGO = cargar_logo()


def fondo():
    """Fondo carbón con resplandor vino alto. Devuelve RGB 9:16."""
    img = Image.new("RGB", (ANCHO, ALTO), CARBON)
    d = ImageDraw.Draw(img, "RGBA")
    for r in range(640, 0, -40):
        alfa = int(48 * (1 - r / 640))
        d.ellipse([ANCHO / 2 - r, -r * 0.72, ANCHO / 2 + r, r * 0.72], fill=VINO + (alfa,))
    return img


FONDO = fondo()


def cabecera(img, d):
    """Logo v2, REOX LAB y pastilla de herramienta.

    Parámetros: imagen y dibujo. Sin retorno.
    """
    img.paste(LOGO, (52, 40), LOGO)
    texto(d, (188, 62), "REOX LAB", 58, BLANCO, "ExtraBold", "la")
    texto(d, (190, 128), "Ciencia y tecnología sin humo", 30, GRIS, "SemiBold", "la")
    d.rounded_rectangle([52, 178, 560, 236], 29, fill=VINO)
    texto(d, (306, 192), "Simulado con Python / NumPy", 31, BLANCO, "SemiBold")


def fase_en(t):
    """Fase del esqueleto §2.3 en el instante t (segundos).

    Devuelve gancho/a/b/codigo/c/enjambre/tarjeta.
    """
    for limite, nombre in [(3, "gancho"), (13, "a"), (22, "b"),
                           (26, "codigo"), (34, "c"), (42, "enjambre"),
                           (45.1, "tarjeta")]:
        if t < limite:
            return nombre
    return "tarjeta"


def a_px(x, y):
    """Convierte coordenadas de la gráfica (m) a píxeles del panel.

    Parámetros: x, y en m. Devuelve (px, py) con la escala y el
    origen del panel; eje y hacia arriba.
    """
    return ORIGEN[0] + ESCALA * x, ORIGEN[1] - ESCALA * y


def suave(u):
    """Suavizado smoothstep de u en [0, 1]. Devuelve 0..1."""
    u = min(1.0, max(0.0, u))
    return u * u * (3 - 2 * u)


def interpola(t, claves):
    """Interpola un valor entre claves (tiempo, valor) con smoothstep.

    Parámetros: t en s y lista de claves ordenada. Devuelve el
    valor; fuera del rango, el de la clave extrema (pausas).
    """
    if t <= claves[0][0]:
        return claves[0][1]
    for (t0, v0), (t1, v1) in zip(claves, claves[1:]):
        if t <= t1:
            return v0 + (v1 - v0) * suave((t - t0) / (t1 - t0))
    return claves[-1][1]


def ejes(d):
    """Panel con rejilla de 1 m, ejes y rótulos legibles.

    Parámetros: dibujo. Sin retorno.
    """
    d.rounded_rectangle(list(PANEL_XY), 36, fill=PANEL, outline=(70, 62, 58), width=3)
    for m in range(-5, 6):
        x0, y0 = a_px(m, -4.6); x1, y1 = a_px(m, 5.45)
        d.line([x0, y0, x1, y1], fill=(255, 255, 255, 26), width=2)
        x0, y0 = a_px(-5.2, m); x1, y1 = a_px(5.2, m)
        if PANEL_XY[1] < y0 < PANEL_XY[3]:
            d.line([x0, y0, x1, y1], fill=(255, 255, 255, 26), width=2)
    ox, oy = a_px(0, 0)
    d.line([PANEL_XY[0] + 14, oy, PANEL_XY[2] - 14, oy], fill=GRIS + (190,), width=3)
    d.line([ox, PANEL_XY[1] + 14, ox, PANEL_XY[3] - 14], fill=GRIS + (190,), width=3)
    for m in range(-4, 5):
        if m != 0:
            px, _ = a_px(m, 0)
            texto(d, (px, oy + 12), str(m).replace("-", "−"), 30, GRIS, "SemiBold")
    for m in (-4, -2, 2, 4):
        _, py = a_px(0, m)
        texto(d, (ox - 16, py - 18), str(m).replace("-", "−"), 30, GRIS, "SemiBold", "ra")
    texto(d, (PANEL_XY[2] - 30, oy - 52), "x (m)", 34, GRIS, "SemiBold", "ra")
    texto(d, (ox - 20, PANEL_XY[1] + 24), "y (m)", 34, GRIS, "SemiBold", "ra")


def curva(d, a, b, c, color, ancho=9, alfa=255, guiones=False):
    """Dibuja y = a·x² + b·x + c recortada al panel.

    Parámetros: dibujo, coeficientes, color, grosor px, alfa y
    guiones (discontinua). Sin retorno; los tramos fuera del
    panel no se dibujan.
    """
    xs = np.linspace(-5.2, 5.2, 420)
    ys = modelo.parabola(xs, a, b, c)
    tramo = []
    tramos = []
    for x, y in zip(xs, ys):
        if -4.6 <= y <= 5.45:
            tramo.append(a_px(float(x), float(y)))
        elif tramo:
            tramos.append(tramo); tramo = []
    if tramo:
        tramos.append(tramo)
    for tramo in tramos:
        if len(tramo) < 2:
            continue
        if guiones:
            for i in range(0, len(tramo) - 6, 12):
                d.line(tramo[i:i + 7], fill=color + (alfa,), width=ancho, joint="curve")
        else:
            d.line(tramo, fill=color + (alfa,), width=ancho, joint="curve")


def curva_vertice(d, a, h, k, color, ancho=9, alfa=255):
    """Parábola en forma de vértice y = a·(x−h)² + k.

    Parámetros: dibujo, a, vértice (h, k) en m, color, grosor y
    alfa. Sin retorno.
    """
    curva(d, a, -2 * a * h, a * h * h + k, color, ancho, alfa)


def punto(d, x, y, color, radio=16):
    """Punto destacado con borde blanco en (x, y) m.

    Parámetros: dibujo, coordenadas en m, color y radio px.
    Sin retorno.
    """
    px, py = a_px(x, y)
    d.ellipse([px - radio, py - radio, px + radio, py + radio],
              fill=color, outline=BLANCO, width=4)


def familia(d, t, cuantas=7, alfa_base=255):
    """Familia de parábolas morphing con estelas (gancho/código).

    Parámetros: dibujo, t en s, número de curvas y alfa base.
    Sin retorno; a, h, k oscilan con fases distintas por curva
    y cada una deja tres estelas de instantes anteriores.
    """
    for i in range(cuantas):
        fase = i * 2 * math.pi / cuantas
        color = COLORES[i % len(COLORES)]
        for dt, alfa in ((0.36, 26), (0.24, 48), (0.12, 80), (0.0, alfa_base)):
            tt = t - dt
            a = 1.1 + 0.85 * math.sin(1.6 * tt + fase)
            h = 1.9 * math.sin(0.9 * tt + fase * 1.3)
            k = 0.9 * math.sin(1.3 * tt + fase) - 0.5
            curva_vertice(d, a, h, k, color, 9 if dt == 0 else 6, alfa)


def escena_a(d, t):
    """Coeficiente a: barre 0,25→1→4 y se voltea a negativo.

    Parámetros: dibujo y t en s. Sin retorno; dibuja la curva
    con estelas, la recta y = 4 m y el segmento del ancho.
    Devuelve el valor de a para los textos.
    """
    claves = [(3, 0.25), (4, 0.25), (6, 1.0), (7, 1.0),
              (9, 4.0), (10, 4.0), (12.2, -2.0), (13, -2.0)]
    a = interpola(t, claves)
    ejes(d)
    for dt, alfa in ((0.45, 36), (0.3, 60), (0.15, 95)):
        curva(d, interpola(t - dt, claves), 0.0, 0.0, DORADO, 6, alfa)
    if a >= 0.2:
        _, py = a_px(0, 4.0)
        for x0 in range(PANEL_XY[0] + 20, PANEL_XY[2] - 40, 36):
            d.line([x0, py, x0 + 20, py], fill=CIAN + (170,), width=4)
        texto(d, (PANEL_XY[2] - 30, py - 50), "y = 4 m", 34, CIAN, "SemiBold", "ra")
        mitad = modelo.ancho_en_altura(a, 4.0) / 2
        x0, _ = a_px(-mitad, 4.0); x1, _ = a_px(mitad, 4.0)
        d.line([x0, py, x1, py], fill=CIAN, width=12)
        punto(d, -mitad, 4.0, CIAN, 13)
        punto(d, mitad, 4.0, CIAN, 13)
    curva(d, a, 0.0, 0.0, DORADO, 11)
    punto(d, 0.0, 0.0, ROSA, 14)
    return a


def escena_b(d, t):
    """Coeficiente b: el vértice se desliza sobre la guía y = −x².

    Parámetros: dibujo y t en s. Sin retorno; dibuja guía
    discontinua, curva, estela y vértice. Devuelve (b, vx, vy)
    medidos con modelo.vertice para los textos.
    """
    claves = [(13, -4.0), (14, -4.0), (16.5, 0.0), (17.5, 0.0),
              (20.5, 4.0), (22, 4.0)]
    b = interpola(t, claves)
    ejes(d)
    curva(d, -1.0, 0.0, 0.0, CIAN, 5, 200, guiones=True)
    texto(d, (a_px(3.1, 0)[0], a_px(0, -3.4)[1]), "guía y = −x²", 34, CIAN, "SemiBold")
    for dt, alfa in ((0.9, 50), (0.6, 80), (0.3, 120)):
        bb = interpola(t - dt, claves)
        vx, vy = modelo.vertice(1.0, bb, 0.0)
        px, py = a_px(vx, vy)
        d.ellipse([px - 10, py - 10, px + 10, py + 10], fill=ROSA + (alfa,))
    curva(d, 1.0, b, 0.0, DORADO, 11)
    vx, vy = modelo.vertice(1.0, b, 0.0)
    punto(d, vx, vy, ROSA, 17)
    return b, vx, vy


def escena_c(d, t):
    """Coeficiente c: la curva sube sin deformarse, c de −1 a 3.

    Parámetros: dibujo y t en s. Sin retorno; dibuja la curva
    inicial discontinua, fantasmas intermedios, flecha vertical
    del desplazamiento y vértice. Devuelve c para los textos.
    """
    claves = [(26, -1.0), (27, -1.0), (32, 3.0), (34, 3.0)]
    c = interpola(t, claves)
    ejes(d)
    curva(d, 1.0, -2.0, -1.0, GRIS, 6, 190, guiones=True)
    for fantasma in (0.0, 1.0, 2.0):
        if c > fantasma + 0.05:
            curva(d, 1.0, -2.0, fantasma, DORADO, 5, 70)
    curva(d, 1.0, -2.0, c, DORADO, 11)
    if c > -0.85:
        x0, y0 = a_px(1.0, -2.0)
        x1, y1 = a_px(1.0, c - 1.0)
        d.line([x0, y0, x1, y1], fill=ROSA, width=9)
        for s in (1, -1):
            d.line([x1, y1, x1 + s * 20, y1 + 30], fill=ROSA, width=9)
    punto(d, 1.0, c - 1.0, ROSA, 17)
    return c


def enjambre(d, t):
    """Enjambre final: vértices girando en círculo, colores de marca.

    Parámetros: dibujo y t en s. Sin retorno; nueve parábolas
    con a, h, k variando y estelas.
    """
    ejes(d)
    for i in range(9):
        fase = i * 2 * math.pi / 9
        color = COLORES[i % len(COLORES)]
        for dt, alfa in ((0.3, 40), (0.15, 80), (0.0, 255)):
            tt = t - dt
            a = 1.15 + 0.75 * math.sin(1.7 * tt + fase * 2)
            h = 2.4 * math.cos(0.55 * tt + fase)
            k = 1.6 * math.sin(0.55 * tt + fase) - 0.3
            curva_vertice(d, a, h, k, color, 9 if dt == 0 else 6, alfa)


def codigo_breve(d):
    """Fragmento clave de código a mitad del vídeo.

    Parámetros: dibujo. Sin retorno. Cuatro líneas grandes del
    modelo real.
    """
    d.rounded_rectangle([72, 1010, 1008, 1310], 24, fill=(16, 15, 20), outline=DORADO, width=3)
    lineas = ["def parabola(x, a, b, c):",
              "    return a*x*x + b*x + c",
              "ancho_en_altura(4.0)  # 2,00 m",
              "vertice(1.0, -4.0, 0.0)  # (2,00; -4,00)"]
    for i, linea in enumerate(lineas):
        texto(d, (104, 1042 + i * 64), linea, 35,
              VERDE if i >= 2 else BLANCO, "SemiBold", "la")


def tarjeta(d):
    """Tarjeta final de suscripción, solo al final.

    Parámetros: dibujo. Sin retorno.
    """
    d.rounded_rectangle([110, 640, 970, 1240], 44, fill=VINO, outline=DORADO, width=5)
    texto(d, (540, 760), "REOX LAB", 92, BLANCO, "ExtraBold")
    texto(d, (540, 900), "Ciencia y tecnología", 56, BLANCO)
    texto(d, (540, 972), "sin humo", 56, DORADO)
    texto(d, (540, 1100), "@reoxlab", 64, BLANCO, "ExtraBold")
    texto(d, (540, 1330), "Suscríbete para la siguiente simulación", 38, GRIS, "SemiBold")


def fotograma(t):
    """Compone el fotograma completo en el instante t.

    Parámetros: t en segundos. Devuelve imagen RGB 1080×1920.
    """
    img = FONDO.copy(); d = ImageDraw.Draw(img, "RGBA")
    cabecera(img, d)
    fase = fase_en(t)
    if fase == "gancho":
        texto(d, (540, 272), "¿Qué hace cada letra de", 64, BLANCO, "ExtraBold")
        texto(d, (540, 360), "y = a·x² + b·x + c?", 76, DORADO, "ExtraBold")
        ejes(d)
        familia(d, t)
        texto(d, (540, 1516), "Tres letras,", 50, BLANCO)
        texto(d, (540, 1592), "tres movimientos medidos", 50, CIAN)
    elif fase == "a":
        a = escena_a(d, t)
        texto(d, (540, 272), "Coeficiente a", 70, BLANCO, "ExtraBold")
        texto(d, (540, 356), f"y = a·x²   con a = {coma(a)}", 54, DORADO, "ExtraBold")
        if a >= 0.2:
            ancho = modelo.ancho_en_altura(a, 4.0)
            texto(d, (540, 1506), f"ancho a y = 4 m: {coma(ancho)} m", 58, DORADO, "ExtraBold")
            texto(d, (540, 1600), "cuadruplicar a parte el ancho a la mitad", 42, CIAN)
        elif a > -0.2:
            texto(d, (540, 1506), "a pasa por cero…", 58, DORADO, "ExtraBold")
            texto(d, (540, 1600), "la parábola se aplana", 42, CIAN)
        else:
            texto(d, (540, 1506), "a negativo: se voltea", 58, DORADO, "ExtraBold")
            texto(d, (540, 1600), "ahora abre hacia abajo", 42, CIAN)
    elif fase == "b":
        b, vx, vy = escena_b(d, t)
        texto(d, (540, 272), "Coeficiente b", 70, BLANCO, "ExtraBold")
        texto(d, (540, 356), f"y = x² + b·x   con b = {coma(b)}", 54, DORADO, "ExtraBold")
        texto(d, (540, 1506), f"vértice ({coma(vx)}; {coma(vy)}) m", 58, DORADO, "ExtraBold")
        texto(d, (540, 1600), "se desliza en diagonal, sin abrirse", 42, CIAN)
    elif fase == "codigo":
        texto(d, (540, 272), "Así se midió", 72, BLANCO, "ExtraBold")
        ejes(d)
        familia(d, t, cuantas=5, alfa_base=110)
        codigo_breve(d)
        texto(d, (540, 1520), "Código completo en el repo", 42, GRIS, "SemiBold")
    elif fase == "c":
        c = escena_c(d, t)
        texto(d, (540, 272), "Coeficiente c", 70, BLANCO, "ExtraBold")
        texto(d, (540, 356), f"y = x² − 2·x + c   con c = {coma(c)}", 52, DORADO, "ExtraBold")
        texto(d, (540, 1506), f"vértice (1,00; {coma(c - 1.0)}) m", 58, DORADO, "ExtraBold")
        texto(d, (540, 1600), "sube sin deformarse: forma idéntica", 42, CIAN)
    elif fase == "enjambre":
        texto(d, (540, 272), "La familia completa", 68, BLANCO, "ExtraBold")
        texto(d, (540, 356), "y = a·x² + b·x + c", 56, DORADO, "ExtraBold")
        enjambre(d, t)
        texto(d, (540, 1506), "a abre y voltea", 52, DORADO, "ExtraBold")
        texto(d, (540, 1582), "b desliza el vértice", 52, CIAN, "ExtraBold")
        texto(d, (540, 1658), "c levanta", 52, ROSA, "ExtraBold")
    else:
        tarjeta(d)
    if fase != "tarjeta":
        texto(d, (540, 1788), "Música clásica de dominio público, sintetizada en código", 29, GRIS, "SemiBold")
    return img


def main():
    """Renderiza 45,0 s y la portada t=30 s con ffmpeg.

    Sin parámetros. Sin retorno; escribe MP4 y PNG junto al script.
    """
    total = int(DURACION * FPS)
    cmd = ["ffmpeg", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24",
           "-s", f"{ANCHO}x{ALTO}", "-r", str(FPS), "-i", "-",
           "-i", str(MUSICA), "-t", "45.0", "-c:v", "libx264",
           "-pix_fmt", "yuv420p", "-crf", "18", "-preset", "medium",
           "-c:a", "aac", "-b:a", "192k", "-shortest", str(SALIDA)]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for i in range(total):
        proc.stdin.write(fotograma(i / FPS).tobytes())
    proc.stdin.close(); proc.wait()
    fotograma(30.0).save(PORTADA)
    print(SALIDA, PORTADA)


if __name__ == "__main__":
    main()
