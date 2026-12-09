
import unittest

from src.func.rect import isRect
from src.func.square import isSquare
from src.func.triangle import isAcuteTriangle, isRightTriangle
from src.func.area import calcular_area
from src.classes.Figura import Figura


class TestRectangulos(unittest.TestCase):

    def test_rectangulo_alineado(self):
        puntos = [(0, 0), (4, 0), (4, 3), (0, 3)]

        resultado = isRect(puntos)

        self.assertEqual(len(resultado), 1)
        self.assertEqual(resultado[0].tipo, "rectangulo")
        self.assertAlmostEqual(resultado[0].area, 12.0)

    def test_rectangulo_rotado(self):
        puntos = [(0, 0), (2, 1), (0, 5), (-2, 4)]

        resultado = isRect(puntos)

        self.assertEqual(len(resultado), 1)
        self.assertAlmostEqual(resultado[0].area, 10.0)

    def test_no_clasifica_cuadrado_como_rectangulo(self):
        puntos = [(0, 0), (2, 0), (2, 2), (0, 2)]

        self.assertEqual(isRect(puntos), [])

    def test_elimina_puntos_repetidos(self):
        puntos = [(0, 0), (2, 0), (2, 2), (0, 2), (0, 0)]

        self.assertEqual(isRect(puntos), [])

    def test_menos_de_cuatro_puntos(self):
        puntos = [(0, 0), (4, 0), (4, 3)]

        self.assertEqual(isRect(puntos), [])

    def test_lista_vacia(self):
        self.assertEqual(isRect([]), [])


class TestCuadrados(unittest.TestCase):

    def test_cuadrado_alineado(self):
        puntos = [(0, 0), (2, 0), (2, 2), (0, 2)]

        resultado = isSquare(puntos)

        self.assertEqual(len(resultado), 1)
        self.assertEqual(resultado[0].tipo, "cuadrado")
        self.assertAlmostEqual(resultado[0].area, 4.0)

    def test_cuadrado_rotado(self):
        puntos = [(0, 0), (2, 2), (0, 4), (-2, 2)]

        resultado = isSquare(puntos)

        self.assertEqual(len(resultado), 1)
        self.assertAlmostEqual(resultado[0].area, 8.0)

    def test_no_clasifica_rectangulo_como_cuadrado(self):
        puntos = [(0, 0), (4, 0), (4, 3), (0, 3)]

        self.assertEqual(isSquare(puntos), [])

    def test_elimina_puntos_repetidos(self):
        puntos = [(0, 0), (2, 0), (2, 2), (0, 2), (0, 0)]

        resultado = isSquare(puntos)

        self.assertEqual(len(resultado), 1)
        self.assertAlmostEqual(resultado[0].area, 4.0)

    def test_menos_de_cuatro_puntos(self):
        puntos = [(0, 0), (2, 0), (2, 2)]

        self.assertEqual(isSquare(puntos), [])


class TestTriangulos(unittest.TestCase):

    def test_triangulo_acutangulo(self):
        puntos = [(0, 0), (4, 0), (2, 3)]

        resultado = isAcuteTriangle(puntos)

        self.assertEqual(len(resultado), 1)
        self.assertEqual(
            resultado[0].tipo,
            "triangulo acutangulo"
        )
        self.assertAlmostEqual(resultado[0].area, 6.0)

    def test_triangulo_rectangulo(self):
        puntos = [(0, 0), (3, 0), (0, 4)]

        resultado = isRightTriangle(puntos)

        self.assertEqual(len(resultado), 1)
        self.assertEqual(
            resultado[0].tipo,
            "triangulo rectangulo"
        )
        self.assertAlmostEqual(resultado[0].area, 6.0)

    def test_no_clasifica_triangulo_obtusangulo(self):
        puntos = [(0, 0), (4, 0), (2, 1)]

        self.assertEqual(isAcuteTriangle(puntos), [])
        self.assertEqual(isRightTriangle(puntos), [])

    def test_no_clasifica_puntos_colineales(self):
        puntos = [(0, 0), (1, 0), (2, 0)]

        self.assertEqual(isAcuteTriangle(puntos), [])
        self.assertEqual(isRightTriangle(puntos), [])

    def test_elimina_puntos_repetidos(self):
        puntos = [(0, 0), (3, 0), (0, 4), (0, 0)]

        self.assertEqual(len(isRightTriangle(puntos)), 1)

    def test_menos_de_tres_puntos(self):
        puntos = [(0, 0), (3, 0)]

        self.assertEqual(isAcuteTriangle(puntos), [])
        self.assertEqual(isRightTriangle(puntos), [])

    def test_lista_vacia(self):
        self.assertEqual(isAcuteTriangle([]), [])
        self.assertEqual(isRightTriangle([]), [])


class TestConteoDeCombinaciones(unittest.TestCase):

    def test_rectangulo_genera_cuatro_triangulos_rectangulos(self):
        puntos = [(0, 0), (4, 0), (4, 3), (0, 3)]

        resultado = isRightTriangle(puntos)

        self.assertEqual(len(resultado), 4)

    def test_cuadrado_genera_cuatro_triangulos_rectangulos(self):
        puntos = [(0, 0), (2, 0), (2, 2), (0, 2)]

        resultado = isRightTriangle(puntos)

        self.assertEqual(len(resultado), 4)


class TestCalculoAreas(unittest.TestCase):

    def test_area_cuadrado(self):
        aristas = [
            ((0, 0), (2, 0)),
            ((2, 0), (2, 2)),
            ((2, 2), (0, 2)),
            ((0, 2), (0, 0))
        ]

        self.assertAlmostEqual(
            calcular_area("cuadrado", aristas),
            4.0
        )

    def test_area_rectangulo(self):
        aristas = [
            ((0, 0), (4, 0)),
            ((4, 0), (4, 3)),
            ((4, 3), (0, 3)),
            ((0, 3), (0, 0))
        ]

        self.assertAlmostEqual(
            calcular_area("rectangulo", aristas),
            12.0
        )

    def test_area_triangulo(self):
        aristas = [
            ((0, 0), (4, 0)),
            ((4, 0), (2, 3)),
            ((2, 3), (0, 0))
        ]

        self.assertAlmostEqual(
            calcular_area("triangulo acutangulo", aristas),
            6.0
        )

    def test_tipo_de_figura_no_soportado(self):
        with self.assertRaises(ValueError):
            calcular_area("circulo", [])


if __name__ == "__main__":
    unittest.main()
