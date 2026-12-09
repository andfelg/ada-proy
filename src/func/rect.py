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


def _son_diagonales(p, q, r, s):
    """
    Verifica si los segmentos pq y rs son las diagonales de un rectángulo.

    Dos segmentos son diagonales de un rectángulo cuando se bisecan entre sí
    y tienen la misma longitud. Para evitar divisiones y raíces cuadradas se
    comparan las sumas de coordenadas (doble del punto medio) y las distancias
    al cuadrado.
    """
    if p[0] + q[0] != r[0] + s[0] or p[1] + q[1] != r[1] + s[1]:
        return False

    distancia = _distancia2(p, q)
    return distancia == _distancia2(r, s) and distancia > 0


def _es_cuadrado(p, q, r, s):
    """
    Indica si el rectángulo con diagonales pq y rs es un cuadrado.

    En un rectángulo las diagonales son iguales; si además son perpendiculares
    (producto punto igual a cero), la figura es un cuadrado.
    """
    return (p[0] - q[0]) * (r[0] - s[0]) + (p[1] - q[1]) * (r[1] - s[1]) == 0


def _crear_rectangulo(vertices):
    """Crea una Figura de tipo rectángulo con sus aristas y su área."""
    p0, p1, p2, p3 = vertices
    aristas = [
        (p0, p1),
        (p1, p2),
        (p2, p3),
        (p3, p0),
    ]
    area = calcular_area("rectangulo", aristas)
    return Figura("rectangulo", aristas, area)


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


def isRect(puntos):
    """
    Encuentra todos los rectángulos que se pueden formar con una lista de puntos.

    Un rectángulo se identifica con cuatro puntos distintos cuyas diagonales
    se bisecan (tienen el mismo punto medio) y miden lo mismo. Se prueban las
    tres formas posibles de emparejar los cuatro puntos como diagonales:
    (AC, BD), (AB, CD) y (AD, BC). Los cuadrados se excluyen porque el proyecto
    los clasifica de manera independiente y no deben contarse como rectángulos.

    Parámetros:
        puntos: lista de pares de coordenadas (x, y).

    Retorna:
        Lista de objetos Figura. Cada figura tiene tipo "rectangulo", su área
        ya calculada y, en el campo ``puntos``, una lista de aristas dirigidas:
        [(p1, p2), (p2, p3), (p3, p4), (p4, p1)].

    Casos borde:
        - Lista vacía o con menos de cuatro puntos: retorna [].
        - Puntos repetidos: se eliminan antes de buscar, evitando figuras
          degeneradas y resultados duplicados.
        - Puntos colineales: no forman rectángulo, pues no es posible obtener
          dos diagonales distintas con el mismo punto medio y la misma longitud.
        - Cuadrados: se excluyen de la lista de rectángulos.

    Precondiciones:
        Cada punto es un par (x, y) de números. Las comparaciones son
        exactas (==), por lo que los resultados son exactos con coordenadas
        enteras; con decimales no representables exactamente puede perderse
        alguna figura por redondeo.

    Poscondiciones:
        - Cada conjunto de cuatro puntos distintos que forma un rectángulo no
          cuadrado aparece exactamente una vez.
        - Las aristas recorren el borde en orden (no cruzan diagonales) y el
          área es base · altura.
        - La lista de entrada no se modifica.

    Complejidad temporal:
        O(n^4), donde n es la cantidad de puntos únicos, porque se enumeran
        todas las combinaciones de cuatro puntos y cada comprobación es O(1).

    Complejidad espacial:
        O(n + r), donde n es la cantidad de puntos únicos y r es la cantidad de
        rectángulos encontrados. En el peor caso r es O(n^4).

    Pruebas realizadas (python3 -m unittest discover -s tests -v):
        tests/test_algoritmos_geometricos.py: TestRectangulos.
        tests/test_integracion.py: rectángulo rotado, exclusión de cuadrados
        y conteos con las listas de main.py.
    """
    if not puntos:
        return []

    puntos = _puntos_unicos(puntos)
    n = len(puntos)
    if n < 4:
        return []

    rectangulos = []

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
                        if not _es_cuadrado(A, C, B, D):
                            rectangulos.append(
                                _crear_rectangulo((A, B, C, D))
                            )
                    elif _son_diagonales(A, B, C, D):
                        # AB y CD son diagonales; A-C-B-D recorre el borde.
                        if not _es_cuadrado(A, B, C, D):
                            rectangulos.append(
                                _crear_rectangulo((A, C, B, D))
                            )
                    elif _son_diagonales(A, D, B, C):
                        # AD y BC son diagonales; A-B-D-C recorre el borde.
                        if not _es_cuadrado(A, D, B, C):
                            rectangulos.append(
                                _crear_rectangulo((A, B, D, C))
                            )

    return rectangulos
