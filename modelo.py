"""Modelo medido de la familia de parábolas y = a·x² + b·x + c.

Coordenadas en m. Todo se mide numéricamente con Python/NumPy:
el ancho a una altura dada buscando raíces por bisección, el
vértice buscando el cero de la derivada numérica y la forma al
cambiar c comparando curvas punto a punto. Nada se afirma sin
medirlo: las cifras del vídeo salen de resumen().
"""
import numpy as np


def parabola(x, a, b, c):
    """Evalúa y = a·x² + b·x + c.

    Parámetros: x en m (escalar o array) y coeficientes a, b, c
    (a en 1/m, b adimensional, c en m). Devuelve y en m.
    """
    return a * x * x + b * x + c


def raiz_biseccion(funcion, lo, hi, tol=1e-12):
    """Raíz de funcion en [lo, hi] por bisección.

    Parámetros: función continua con cambio de signo en el
    intervalo y tolerancia en m. Devuelve la raíz aproximada.
    Lanza ValueError si no hay cambio de signo.
    """
    flo, fhi = funcion(lo), funcion(hi)
    if flo == 0.0:
        return lo
    if flo * fhi > 0:
        raise ValueError("sin cambio de signo en el intervalo")
    for _ in range(200):
        mid = 0.5 * (lo + hi)
        if hi - lo < tol:
            return mid
        if funcion(mid) * flo <= 0:
            hi = mid
        else:
            lo, flo = mid, funcion(mid)
    return 0.5 * (lo + hi)


def ancho_en_altura(a, altura=4.0):
    """Ancho de y = a·x² a la altura dada, medido por raíces.

    Parámetros: a > 0 en 1/m y altura en m. Devuelve el ancho
    en m: distancia entre las dos raíces de a·x² − altura,
    buscadas por bisección (la derecha en [0, 100] m y la
    izquierda en [−100, 0] m).
    """
    if a <= 0:
        raise ValueError("con a <= 0 la parábola no llega a la altura")
    derecha = raiz_biseccion(lambda x: a * x * x - altura, 0.0, 100.0)
    izquierda = raiz_biseccion(lambda x: a * x * x - altura, -100.0, 0.0)
    return derecha - izquierda


def derivada_numerica(a, b, c, x, h=1e-5):
    """Derivada dy/dx por diferencia central.

    Parámetros: coeficientes a, b, c, punto x en m y paso h en m.
    Devuelve la pendiente adimensional en ese punto.
    """
    return (parabola(x + h, a, b, c) - parabola(x - h, a, b, c)) / (2 * h)


def vertice(a, b, c):
    """Vértice medido: cero de la derivada numérica por bisección.

    Parámetros: coeficientes a (≠ 0), b, c. Devuelve (x, y) en m
    del vértice; x sale de anular la derivada numérica en
    [−50, 50] m e y de evaluar la parábola ahí.
    """
    if a == 0:
        raise ValueError("con a = 0 no hay parábola ni vértice")
    x = raiz_biseccion(lambda t: derivada_numerica(a, b, c, t), -50.0, 50.0)
    return x, float(parabola(x, a, b, c))


def diferencia_entre_curvas(c1, c2, a=1.0, b=-2.0):
    """Comparación punto a punto de dos curvas que solo difieren en c.

    Parámetros: c1 y c2 en m, con a y b comunes. Devuelve
    (diferencia media, desviación máxima) en m sobre x en
    [−5, 5] m: si la forma no cambia, la diferencia es Δc
    constante y la desviación máxima es ~0.
    """
    x = np.linspace(-5.0, 5.0, 20001)
    dif = parabola(x, a, b, c2) - parabola(x, a, b, c1)
    return float(dif.mean()), float(np.abs(dif - dif.mean()).max())


def resumen():
    """Cifras del vídeo, todas medidas con las funciones de arriba.

    Sin parámetros. Devuelve dict con anchos a y = 4 m para
    a = 0,25/1/4, vértices de y = x² + b·x para b = −4/0/4
    (sobre la guía y = −x²), vértices de y = x² − 2x + c para
    c = −1/3 y la diferencia entre esas dos curvas.
    """
    r = {}
    for a in (0.25, 1.0, 4.0):
        r[f"ancho_a{a}"] = ancho_en_altura(a, 4.0)
    for b in (-4.0, 0.0, 4.0):
        x, y = vertice(1.0, b, 0.0)
        r[f"vertice_b{b}"] = (x, y)
        # Desviación del vértice respecto a la guía y = −x².
        r[f"guia_b{b}"] = abs(y + x * x)
    for c in (-1.0, 3.0):
        r[f"vertice_c{c}"] = vertice(1.0, -2.0, c)
    media, desviacion = diferencia_entre_curvas(-1.0, 3.0)
    r["dif_c_media"] = media
    r["dif_c_desviacion_max"] = desviacion
    return r


if __name__ == "__main__":
    for clave, valor in resumen().items():
        print(clave, valor)
