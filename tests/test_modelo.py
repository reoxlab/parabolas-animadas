"""Pruebas del modelo de parábolas: valores analíticos conocidos."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import modelo  # noqa: E402

RES = modelo.resumen()


def test_ancho_segun_a():
    """A y=4 m: a=0,25 ancho 8 m, a=1 ancho 4 m, a=4 ancho 2 m."""
    assert abs(RES["ancho_a0.25"] - 8.0) < 1e-9
    assert abs(RES["ancho_a1.0"] - 4.0) < 1e-9
    assert abs(RES["ancho_a4.0"] - 2.0) < 1e-9


def test_cuadruplicar_a_parte_el_ancho():
    """Cuadruplicar a parte el ancho a la mitad, dos veces seguidas."""
    assert abs(RES["ancho_a0.25"] / RES["ancho_a1.0"] - 2.0) < 1e-9
    assert abs(RES["ancho_a1.0"] / RES["ancho_a4.0"] - 2.0) < 1e-9


def test_vertices_segun_b():
    """y=x²+b·x: b=−4 vértice (2,−4), b=0 (0,0), b=4 (−2,−4)."""
    assert abs(RES["vertice_b-4.0"][0] - 2.0) < 1e-9
    assert abs(RES["vertice_b-4.0"][1] + 4.0) < 1e-9
    assert abs(RES["vertice_b0.0"][0]) < 1e-9
    assert abs(RES["vertice_b0.0"][1]) < 1e-9
    assert abs(RES["vertice_b4.0"][0] + 2.0) < 1e-9
    assert abs(RES["vertice_b4.0"][1] + 4.0) < 1e-9


def test_vertice_sobre_la_guia():
    """El vértice de y=x²+b·x se desliza sobre la guía y=−x²."""
    for b in (-4.0, 0.0, 4.0):
        assert RES[f"guia_b{b}"] < 1e-9
    # También con un b intermedio cualquiera.
    x, y = modelo.vertice(1.0, 1.7, 0.0)
    assert abs(y + x * x) < 1e-9


def test_vertices_segun_c():
    """y=x²−2x+c: vértice (1, c−1); c=−1 da (1,−2), c=3 da (1,2)."""
    assert abs(RES["vertice_c-1.0"][0] - 1.0) < 1e-9
    assert abs(RES["vertice_c-1.0"][1] + 2.0) < 1e-9
    assert abs(RES["vertice_c3.0"][0] - 1.0) < 1e-9
    assert abs(RES["vertice_c3.0"][1] - 2.0) < 1e-9


def test_c_no_deforma():
    """Entre c=−1 y c=3 la diferencia es Δc=4 m constante en todo x."""
    assert abs(RES["dif_c_media"] - 4.0) < 1e-9
    assert RES["dif_c_desviacion_max"] < 1e-9
