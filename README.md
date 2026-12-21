# parabolas-animadas — Reox Lab
Vídeo 45,0 s 1080×1920: la familia animada y = a·x² + b·x + c,
medida con Python/NumPy. Qué hace cada coeficiente:
- **a abre y voltea**: a y = 4 m el ancho pasa de 8,00 m
  (a = 0,25) a 4,00 m (a = 1) a 2,00 m (a = 4); cuadruplicar
  a parte el ancho a la mitad. Con a negativo abre hacia abajo.
- **b desliza el vértice**: en y = x² + b·x el vértice va de
  (2,00; −4,00) m con b = −4 a (0,00; 0,00) m con b = 0 a
  (−2,00; −4,00) m con b = 4, deslizándose sobre la guía
  y = −x² sin que la curva se abra ni se cierre.
- **c levanta**: en y = x² − 2·x + c, al pasar c de −1 a 3 el
  vértice sube de (1,00; −2,00) m a (1,00; 2,00) m y la forma
  es idéntica: la diferencia entre curvas es Δc = 4,00 m
  constante en todo x (desviación máxima medida ~0).
Música clásica de dominio público, sintetizada en código
(Tocata de Bach, versión techno).
Uso: `python3 modelo.py` imprime las cifras; `python3 render.py`
renderiza el MP4 y la portada; `pytest tests/` verifica el modelo.
