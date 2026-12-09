class Figura:
    """
    Figura geométrica encontrada por los algoritmos de reconocimiento.

    Atributos:
        tipo: "rectangulo", "cuadrado", "triangulo acutangulo" o
            "triangulo rectangulo".
        puntos: lista de aristas dirigidas que recorren el borde, por ejemplo
            [(p1, p2), (p2, p3), (p3, p1)]. Los vértices son el primer punto
            de cada arista.
        area: área de la figura, calculada por ``calcular_area``.
    """

    def __init__(self, tipo, puntos, area=0):
        """ 
        tipos: rectangulo, cuadrado,
        triangulo acutangulo y triangulo rectangulo

        El área es opcional para conservar la compatibilidad con las figuras
        que todavía se crean sin cálculo previo.
        """
        self.tipo = tipo
        self.puntos = puntos
        self.area = area

    def obtener_puntos(self):
        """Retorna la lista de aristas de la figura. O(1)."""
        return self.puntos

    def mostrar_informacion(self):
        """Imprime tipo, aristas y área por consola. O(k), k = aristas."""
        print("Tipo:", self.tipo)
        print("Puntos:", self.puntos)
        print("Área:", self.area)