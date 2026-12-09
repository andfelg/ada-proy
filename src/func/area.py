"""Cálculo de áreas por tipo de figura y ordenamiento por área."""


def area_cuadrado(aristas):
    """
    Calcula el área de un cuadrado a partir de sus aristas dirigidas.

    Como todos los lados miden lo mismo, se toma la longitud del primer lado
    y se eleva al cuadrado.

    Parámetros:
        aristas: lista de aristas dirigidas [(p1, p2), (p2, p3), ...].

    Retorna:
        El área del cuadrado o 0.0 si no hay aristas.

    Precondiciones:
        Las aristas pertenecen a un cuadrado (lo garantiza isSquare).

    Poscondiciones:
        Retorna lado² = dx² + dy² del primer lado; el valor es >= 0.

    Complejidad temporal: O(1). Complejidad espacial: O(1).
    """
    if not aristas:
        return 0.0

    (x1, y1), (x2, y2) = aristas[0]
    lado_x = x2 - x1
    lado_y = y2 - y1
    return float(lado_x * lado_x + lado_y * lado_y)


def area_rectangulo(aristas):
    """
    Calcula el área de un rectángulo a partir de sus aristas dirigidas.

    Las dos primeras aristas son perpendiculares, por lo que el valor absoluto
    de su producto cruz equivale a base por altura.

    Parámetros:
        aristas: lista de aristas dirigidas [(p1, p2), (p2, p3), ...].

    Retorna:
        El área del rectángulo o 0.0 si no hay al menos dos aristas.

    Precondiciones:
        Las dos primeras aristas son consecutivas y perpendiculares (lo
        garantiza isRect al recorrer el borde).

    Poscondiciones:
        Retorna |u x v| = |u|·|v| = base · altura; el valor es >= 0.

    Complejidad temporal: O(1). Complejidad espacial: O(1).
    """
    if not aristas or len(aristas) < 2:
        return 0.0

    (x1, y1), (x2, y2) = aristas[0]
    _, (x3, y3) = aristas[1]

    producto_cruz = (x2 - x1) * (y3 - y2) - (y2 - y1) * (x3 - x2)
    return float(abs(producto_cruz))


def area_triangulo(aristas):
    """
    Calcula el área de un triángulo a partir de sus aristas dirigidas.

    Se usa el producto cruz de dos lados consecutivos dividido entre dos,
    que equivale a base por altura entre dos.

    Parámetros:
        aristas: lista de aristas dirigidas [(p1, p2), (p2, p3), (p3, p1)].

    Retorna:
        El área del triángulo o 0.0 si no hay al menos dos aristas.

    Precondiciones:
        Las dos primeras aristas son consecutivas: (p1, p2) y (p2, p3).

    Poscondiciones:
        Retorna |(p2 - p1) x (p3 - p1)| / 2; vale 0 si los puntos son
        colineales.

    Complejidad temporal: O(1). Complejidad espacial: O(1).
    """
    if not aristas or len(aristas) < 2:
        return 0.0

    (x1, y1), (x2, y2) = aristas[0]
    _, (x3, y3) = aristas[1]

    producto_cruz = (x2 - x1) * (y3 - y1) - (y2 - y1) * (x3 - x1)
    return abs(producto_cruz) / 2.0


def calcular_area(tipo, aristas):
    """
    Selecciona la función de área según el tipo de figura.

    Parámetros:
        tipo: nombre de la figura ("cuadrado", "rectangulo",
            "triangulo acutangulo" o "triangulo rectangulo").
        aristas: lista de aristas dirigidas de la figura.

    Retorna:
        El área calculada por la función correspondiente.

    Excepción:
        ValueError si el tipo de figura no está soportado.

    Complejidad temporal: O(1). Complejidad espacial: O(1).
    """
    if tipo == "cuadrado":
        return area_cuadrado(aristas)
    if tipo == "rectangulo":
        return area_rectangulo(aristas)
    if tipo in ("triangulo acutangulo", "triangulo rectangulo"):
        return area_triangulo(aristas)

    raise ValueError(f"Tipo de figura no soportado: {tipo!r}")


def _area_numerica(figura):
    """
    Obtiene el área de una figura de forma segura para ordenar.

    Retorna ``float(figura.area)``, o 0.0 si el atributo falta o no es
    numérico. Sirve tanto para Figura como para FiguraItem de la interfaz.

    Complejidad temporal: O(1). Complejidad espacial: O(1).
    """
    try:
        return float(getattr(figura, "area", 0) or 0)
    except (TypeError, ValueError):
        return 0.0


def _mezclar(izquierda, derecha):
    """
    Mezcla dos listas ordenadas por área en una sola lista ordenada.

    Parámetros:
        izquierda, derecha: listas de figuras, cada una ordenada por área.

    Retorna:
        Nueva lista con todos los elementos de ambas, en orden ascendente.

    Precondiciones:
        Cada lista de entrada ya está ordenada de menor a mayor área.

    Poscondiciones:
        La salida tiene len(izquierda) + len(derecha) elementos y está
        ordenada. Como se compara con <=, a igual área va primero el elemento
        de ``izquierda``: la mezcla es estable.

    Procedimiento:
        Dos índices avanzan por las listas; en cada paso se copia el menor de
        los dos elementos actuales. Cuando una lista se agota, se copia el
        resto de la otra.

    Complejidad temporal:
        O(m + n), con m y n las longitudes: cada elemento se copia una vez.

    Complejidad espacial:
        O(m + n) por la lista resultado.
    """
    resultado = []
    i = 0
    j = 0

    while i < len(izquierda) and j < len(derecha):
        if _area_numerica(izquierda[i]) <= _area_numerica(derecha[j]):
            resultado.append(izquierda[i])
            i += 1
        else:
            resultado.append(derecha[j])
            j += 1

    resultado.extend(izquierda[i:])
    resultado.extend(derecha[j:])
    return resultado


def ordenar_por_area(figuras):
    """
    Ordena figuras de menor a mayor área mediante Merge Sort.

    Parámetros:
        figuras: lista de objetos Figura.

    Retorna:
        Una nueva lista ordenada por el campo ``area``.

    Precondiciones:
        Cada elemento tiene un atributo ``area`` numérico (Figura o
        FiguraItem). Si falta o no es numérico, se toma como 0.

    Poscondiciones:
        - La lista retornada contiene exactamente los mismos objetos que la
          entrada, en orden ascendente de área.
        - El orden es estable: a igual área se conserva el orden de llegada.
        - La lista de entrada no se modifica.

    Procedimiento (divide y vencerás):
        1. Caso base: una lista de 0 o 1 elementos ya está ordenada.
        2. Dividir la lista por la mitad.
        3. Ordenar recursivamente cada mitad.
        4. Mezclar las dos mitades ordenadas con ``_mezclar``.

    Complejidad temporal:
        T(f) = 2·T(f/2) + O(f), que da O(f log f) en el mejor, el promedio y
        el peor caso, donde f es la cantidad de figuras.

    Complejidad espacial:
        O(f) de memoria auxiliar en cada momento (las sublistas y la mezcla)
        más O(log f) de profundidad de recursión.

    Pruebas realizadas (python3 -m unittest discover -s tests -v):
        tests/test_integracion.py, clases TestMergeSortEnLaIntegracion y
        TestListasMixtasYAreasIguales (orden ascendente, estabilidad con
        áreas iguales y uso de Merge Sort en lugar de sorted() en la
        interfaz).
    """
    if len(figuras) <= 1:
        return list(figuras)

    medio = len(figuras) // 2
    izquierda = ordenar_por_area(figuras[:medio])
    derecha = ordenar_por_area(figuras[medio:])
    return _mezclar(izquierda, derecha)
