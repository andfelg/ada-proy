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
    """
    if tipo == "cuadrado":
        return area_cuadrado(aristas)
    if tipo == "rectangulo":
        return area_rectangulo(aristas)
    if tipo in ("triangulo acutangulo", "triangulo rectangulo"):
        return area_triangulo(aristas)

    raise ValueError(f"Tipo de figura no soportado: {tipo!r}")


def _area_numerica(figura):
    """Obtiene el área de una figura de forma segura para ordenar."""
    try:
        return float(getattr(figura, "area", 0) or 0)
    except (TypeError, ValueError):
        return 0.0


def _mezclar(izquierda, derecha):
    """Mezcla dos listas ordenadas por área de menor a mayor."""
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

    Complejidad temporal:
        O(f log f), donde f es la cantidad de figuras.

    Complejidad espacial:
        O(f), por las listas auxiliares del algoritmo.
    """
    if len(figuras) <= 1:
        return list(figuras)

    medio = len(figuras) // 2
    izquierda = ordenar_por_area(figuras[:medio])
    derecha = ordenar_por_area(figuras[medio:])
    return _mezclar(izquierda, derecha)
