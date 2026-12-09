class Figura:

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
        return self.puntos

    def mostrar_informacion(self):
        print("Tipo:", self.tipo)
        print("Puntos:", self.puntos)
        print("Área:", self.area)