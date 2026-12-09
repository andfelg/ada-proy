try:
    from classes.Figura import Figura
    from func.area import calcular_area
except ModuleNotFoundError:  # Permite importar los módulos desde la raíz del proyecto.
    from src.classes.Figura import Figura
    from src.func.area import calcular_area


def _distancia2(p, q):
    """Retorna la distancia al cuadrado entre dos puntos, sin calcular raíz."""
    return (p[0] - q[0]) ** 2 + (p[1] - q[1]) ** 2


def _mismo_punto(p, q):
    """Indica si dos puntos tienen exactamente las mismas coordenadas."""
    return p[0] == q[0] and p[1] == q[1]


def _puntos_unicos(puntos):
    """
    Elimina puntos repetidos conservando el orden de aparición.

    Complejidad temporal: O(n²), pues compara cada punto con los ya
    aceptados; queda dominada por la búsqueda de figuras.
    Complejidad espacial: O(n).
    """
    unicos = []
    for punto in puntos:
        if not any(_mismo_punto(punto, otro) for otro in unicos):
            unicos.append(punto)
    return unicos


def _son_diagonales(p, q, r, s):
    """
    Verifica si pq y rs se bisecan y tienen la misma longitud.

    Para un cuadrado, sus diagonales cumplen ambas condiciones. Se comparan
    sumas de coordenadas y distancias al cuadrado para evitar divisiones y
    raíces.
    """
    if p[0] + q[0] != r[0] + s[0] or p[1] + q[1] != r[1] + s[1]:
        return False

    distancia = _distancia2(p, q)
    return distancia == _distancia2(r, s) and distancia > 0


def _diagonales_perpendiculares(p, q, r, s):
    """Comprueba con producto punto si las diagonales pq y rs son perpendiculares."""
    return (p[0] - q[0]) * (r[0] - s[0]) + (p[1] - q[1]) * (r[1] - s[1]) == 0


def _crear_cuadrado(vertices):
    """Crea una Figura de tipo cuadrado con sus aristas y su área."""
    p0, p1, p2, p3 = vertices
    aristas = [
        (p0, p1),
        (p1, p2),
        (p2, p3),
        (p3, p0),
    ]
    area = calcular_area("cuadrado", aristas)
    return Figura("cuadrado", aristas, area)


def isSquare(puntos):
    """
    Encuentra todos los cuadrados que se pueden formar con una lista de puntos.

    Un cuadrado es un rectángulo cuyas diagonales, además de ser iguales y
    bisecarse, son perpendiculares. Se prueban las tres formas posibles de
    emparejar cuatro puntos como diagonales: (AC, BD), (AB, CD) y (AD, BC).

    Parámetros:
        puntos: lista de pares de coordenadas (x, y).

    Retorna:
        Lista de objetos Figura. Cada figura tiene tipo "cuadrado", su área
        ya calculada y, en el campo ``puntos``, una lista de aristas dirigidas.

    Casos borde:
        - Lista vacía o con menos de cuatro puntos: retorna [].
        - Puntos repetidos: se eliminan antes de buscar.
        - Puntos colineales o rectángulos no cuadrados: no se agregan.
        - Cuadrados rotados: se detectan igual que los alineados a los ejes.

    Precondiciones:
        Cada punto es un par (x, y) de números. Las comparaciones son
        exactas (==), por lo que los resultados son exactos con coordenadas
        enteras; con decimales no representables exactamente puede perderse
        alguna figura por redondeo.

    Poscondiciones:
        - Cada conjunto de cuatro puntos distintos que forma un cuadrado
          aparece exactamente una vez.
        - Las aristas recorren el borde en orden y el área es lado².
        - La lista de entrada no se modifica.

    Complejidad temporal:
        O(n^4), porque se enumeran todas las combinaciones de cuatro puntos.

    Complejidad espacial:
        O(n + r), donde n es la cantidad de puntos únicos y r la cantidad de
        cuadrados encontrados. En el peor caso r es O(n^4).

    Pruebas realizadas (python3 -m unittest discover -s tests -v):
        tests/test_algoritmos_geometricos.py: TestCuadrados.
        tests/test_integracion.py: cuadrado rotado, puntos repetidos y áreas
        iguales en listas distintas.
    """
    if not puntos:
        return []

    puntos = _puntos_unicos(puntos)
    n = len(puntos)
    if n < 4:
        return []

    cuadrados = []

    for a in range(n - 3):
        for b in range(a + 1, n - 2):
            for c in range(b + 1, n - 1):
                for d in range(c + 1, n):
                    A = puntos[a]
                    B = puntos[b]
                    C = puntos[c]
                    D = puntos[d]

                    if _son_diagonales(A, C, B, D):
                        # AC y BD son diagonales; A-B-C-D recorre el borde.
                        if _diagonales_perpendiculares(A, C, B, D):
                            cuadrados.append(
                                _crear_cuadrado((A, B, C, D))
                            )
                    elif _son_diagonales(A, B, C, D):
                        # AB y CD son diagonales; A-C-B-D recorre el borde.
                        if _diagonales_perpendiculares(A, B, C, D):
                            cuadrados.append(
                                _crear_cuadrado((A, C, B, D))
                            )
                    elif _son_diagonales(A, D, B, C):
                        # AD y BC son diagonales; A-B-D-C recorre el borde.
                        if _diagonales_perpendiculares(A, D, B, C):
                            cuadrados.append(
                                _crear_cuadrado((A, B, D, C))
                            )

    return cuadrados
