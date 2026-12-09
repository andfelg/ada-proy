"""Punto de entrada y listas de puntos para las pruebas de la aplicación."""

from src.comp.menu import ejecutar_app
from src.func.area import ordenar_por_area
from src.func.rect import isRect
from src.func.square import isSquare
from src.func.triangle import isAcuteTriangle, isRightTriangle


def listas_ejemplo():
    """
    Listas de puntos usadas para la demostración.

    Cada elemento es únicamente una lista de coordenadas. Las figuras no se
    escriben a mano: se obtienen al pasar estas listas por los algoritmos de
    reconocimiento.
    """
    return [
        # Rectángulo 4x3 con un punto adicional.
        [(0, 0), (4, 0), (4, 3), (0, 3), (8, 8)],
        # Dos cuadrados de tamaños diferentes.
        [(1, 1), (4, 1), (4, 4), (1, 4), (6, 2), (8, 2), (8, 4), (6, 4)],
        # Dos triángulos acutángulos.
        [(0, 0), (4, 0), (2, 3), (6, 0), (10, 0), (7, 4)],
        # Figuras mixtas: rectángulo y triángulos rectángulos.
        [
            (7, -1),
            (12, -1),
            (12, 1),
            (7, 1),
            (0, 5),
            (4, 5),
            (0, 8),
            (7, 5),
            (11, 5),
            (7, 8),
        ],
    ]




def detectar_figuras(listas):
    """
    Envía cada lista a las funciones de reconocimiento de figuras.

    Los algoritmos crean cada Figura con su área ya calculada. Aquí solo se
    reúnen los resultados y se ordenan de menor a mayor área.

    Parámetros:
        listas: lista de listas de puntos.

    Retorna:
        Lista de objetos Figura producidos por los algoritmos, ordenada de
        menor a mayor área.

    Complejidad temporal:
        Dominada por la detección de rectángulos y cuadrados, que es O(n^4)
        por lista. Los triángulos aportan O(n^3) por lista.

    Complejidad espacial:
        O(f), donde f es la cantidad de figuras encontradas.
    """
    figuras = []

    for puntos in listas:
        figuras.extend(isRect(puntos))
        figuras.extend(isSquare(puntos))
        figuras.extend(isAcuteTriangle(puntos))
        figuras.extend(isRightTriangle(puntos))

    return ordenar_por_area(figuras)


def main():
    """Obtiene las figuras desde las listas y abre la interfaz gráfica."""
    listas = listas_ejemplo()
    figuras = detectar_figuras(listas)
    ejecutar_app(figuras=figuras, listas_puntos=listas)


if __name__ == "__main__":
    main()
