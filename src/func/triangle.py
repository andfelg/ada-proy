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


def _lados_al_cuadrado(p, q, r):
    """
    Devuelve los tres lados al cuadrado, del menor al mayor.

    Usa sorted() sobre tres números solo para identificar el lado mayor; no
    interviene en el ordenamiento de figuras por área.
    Complejidad temporal: O(1). Complejidad espacial: O(1).
    """
    return sorted(
        (
            _distancia2(p, q),
            _distancia2(q, r),
            _distancia2(r, p),
        )
    )


def _crear_triangulo(tipo, p, q, r):
    """Crea una Figura triangular con sus aristas y su área."""
    aristas = [
        (p, q),
        (q, r),
        (r, p),
    ]
    area = calcular_area(tipo, aristas)
    return Figura(tipo, aristas, area)


def isAcuteTriangle(puntos):
    """
    Encuentra todos los triángulos acutángulos de una lista de puntos.

    Un triángulo es acutángulo si sus tres ángulos son agudos. Si sus lados
    al cuadrado son a <= b <= c, esto equivale a c < a + b. La condición
    también descarta triángulos rectángulos, obtusángulos y puntos colineales.

    Parámetros:
        puntos: lista de pares de coordenadas (x, y).

    Retorna:
        Lista de objetos Figura de tipo "triangulo acutangulo" con su área
        ya calculada.

    Casos borde:
        - Lista vacía o con menos de tres puntos: retorna [].
        - Puntos repetidos: se eliminan antes de buscar.
        - Puntos colineales: no se agregan porque no forman un triángulo real.
        - Triángulos rectángulos u obtusángulos: no se agregan.

    Precondiciones:
        Cada punto es un par (x, y) de números. Las comparaciones son
        exactas (==), por lo que los resultados son exactos con coordenadas
        enteras; con decimales no representables exactamente puede perderse
        alguna figura por redondeo.

    Poscondiciones:
        - Cada trío de puntos distintos que forma un triángulo acutángulo
          aparece exactamente una vez, con área = |producto cruz| / 2.
        - La lista de entrada no se modifica.

    Complejidad temporal:
        O(n^3), porque se enumeran todas las combinaciones de tres puntos.

    Complejidad espacial:
        O(n + r), donde n es la cantidad de puntos únicos y r la cantidad de
        triángulos encontrados. En el peor caso r es O(n^3).

    Pruebas realizadas (python3 -m unittest discover -s tests -v):
        tests/test_algoritmos_geometricos.py: TestTriangulos y
        TestConteoDeCombinaciones. tests/test_integracion.py: casos límite,
        puntos repetidos, figuras rotadas y listas mixtas.
    """
    if not puntos:
        return []

    puntos = _puntos_unicos(puntos)
    n = len(puntos)
    if n < 3:
        return []

    triangulos = []

    for a in range(n - 2):
        for b in range(a + 1, n - 1):
            for c in range(b + 1, n):
                p = puntos[a]
                q = puntos[b]
                r = puntos[c]

                lado1, lado2, lado3 = _lados_al_cuadrado(p, q, r)

                # lado3 < lado1 + lado2 equivale a que el mayor ángulo sea agudo.
                if lado1 > 0 and lado3 < lado1 + lado2:
                    triangulos.append(
                        _crear_triangulo(
                            "triangulo acutangulo",
                            p,
                            q,
                            r,
                        )
                    )

    return triangulos


def isRightTriangle(puntos):
    """
    Encuentra todos los triángulos rectángulos de una lista de puntos.

    Si los lados al cuadrado son a <= b <= c, el triángulo es rectángulo
    cuando c == a + b, que es la relación de Pitágoras. La comparación exacta
    descarta triángulos acutángulos, obtusángulos y puntos colineales.

    Parámetros:
        puntos: lista de pares de coordenadas (x, y).

    Retorna:
        Lista de objetos Figura de tipo "triangulo rectangulo" con su área
        ya calculada.

    Casos borde:
        - Lista vacía o con menos de tres puntos: retorna [].
        - Puntos repetidos: se eliminan antes de buscar.
        - Puntos colineales: no se agregan porque no forman un triángulo real.
        - Triángulos acutángulos u obtusángulos: no se agregan.

    Precondiciones:
        Cada punto es un par (x, y) de números. Las comparaciones son
        exactas (==), por lo que los resultados son exactos con coordenadas
        enteras; con decimales no representables exactamente puede perderse
        alguna figura por redondeo.

    Poscondiciones:
        - Cada trío de puntos distintos que forma un triángulo rectángulo
          aparece exactamente una vez, con área = |producto cruz| / 2.
        - La lista de entrada no se modifica.

    Complejidad temporal:
        O(n^3), porque se enumeran todas las combinaciones de tres puntos.

    Complejidad espacial:
        O(n + r), donde n es la cantidad de puntos únicos y r la cantidad de
        triángulos encontrados. En el peor caso r es O(n^3).

    Pruebas realizadas (python3 -m unittest discover -s tests -v):
        tests/test_algoritmos_geometricos.py: TestTriangulos y
        TestConteoDeCombinaciones. tests/test_integracion.py: casos límite,
        puntos repetidos, figuras rotadas y listas mixtas.
    """
    if not puntos:
        return []

    puntos = _puntos_unicos(puntos)
    n = len(puntos)
    if n < 3:
        return []

    triangulos = []

    for a in range(n - 2):
        for b in range(a + 1, n - 1):
            for c in range(b + 1, n):
                p = puntos[a]
                q = puntos[b]
                r = puntos[c]

                lado1, lado2, lado3 = _lados_al_cuadrado(p, q, r)

                # Teorema de Pitágoras: el mayor lado al cuadrado es la suma
                # de los otros dos. lado1 > 0 evita puntos repetidos.
                if lado1 > 0 and lado3 == lado1 + lado2:
                    triangulos.append(
                        _crear_triangulo(
                            "triangulo rectangulo",
                            p,
                            q,
                            r,
                        )
                    )

    return triangulos
