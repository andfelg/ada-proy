"""
Pruebas de integración: listas de puntos -> algoritmos -> Merge Sort ->
FiguraItem -> pantallas Tkinter.

Cada resultado esperado está calculado a mano en el comentario del caso.
Notación: d²(P, Q) es la distancia al cuadrado. Un triángulo con lados al
cuadrado a <= b <= c es rectángulo si c == a + b y acutángulo si c < a + b.

Ejecutar desde la raíz del proyecto:
    python3 -m unittest discover -s tests -v

Las pruebas de la clase TestPantallasTkinter necesitan una pantalla gráfica;
si no la hay, se omiten (skip) y el resto se sigue ejecutando.
"""

import builtins
import tkinter as tk
import unittest
from unittest import mock

from main import detectar_figuras, listas_ejemplo
from src.classes.Figura import Figura
from src.comp import menu
from src.func.area import ordenar_por_area


def _tipos(figuras):
    return [figura.tipo for figura in figuras]


def _conteo(figuras):
    conteo = {tipo["clave"]: 0 for tipo in menu.TIPOS}
    for figura in figuras:
        conteo[figura.tipo] += 1
    return conteo


def _area_mostrada(texto):
    """Lee un área tal como la muestra la interfaz (coma decimal: "4,5")."""
    return float(texto.replace(",", "."))


def _vertices(figura):
    """Vértices de una Figura: origen de cada arista dirigida."""
    return [arista[0] for arista in figura.puntos]


# ---------------------------------------------------------------------------
# Casos de prueba
# ---------------------------------------------------------------------------

# Cuadrado de lado 2 con un punto repetido dos veces.
# Puntos únicos: A(0,0) B(2,0) C(2,2) D(0,2).
#   - 1 cuadrado, área 2² = 4. No es rectángulo (los cuadrados van aparte).
#   - C(4,3) = 4 tríos de esquinas; cada uno tiene catetos 2 y 2 (lados²
#     4, 4, 8 -> 8 == 4 + 4): 4 triángulos rectángulos de área 2·2/2 = 2.
REPETIDOS = [(0, 0), (2, 0), (2, 2), (0, 2), (0, 0), (2, 2)]

# Cuadrado rotado: lados (2,1), (-1,2), (-2,-1), (1,-2), todos con d² = 5 y
# perpendiculares ((2,1)·(-1,2) = 0).
#   - 1 cuadrado de área 5.
#   - 4 triángulos rectángulos (lados² 5, 5, 10) de área 5/2 = 2,5.
CUADRADO_ROTADO = [(0, 0), (2, 1), (1, 3), (-1, 2)]

# Rectángulo no alineado con los ejes: lados (2,2) y (-1,1),
# perpendiculares ((2,2)·(-1,1) = 0), con d² = 8 y d² = 2 (no es cuadrado).
#   - 1 rectángulo de área √8·√2 = 4.
#   - 4 triángulos rectángulos (lados² 2, 8, 10) de área 4/2 = 2.
RECTANGULO_ROTADO = [(0, 0), (2, 2), (1, 3), (-1, 1)]

# Lista con varios tipos y áreas repetidas entre tipos distintos.
# A(0,0) B(2,0) C(2,2) D(0,2) E(1,4).
#   Cuadriláteros: ABCD es un cuadrado de área 4. E está fuera del cuadrado, y
#     un rectángulo con tres esquinas del cuadrado solo puede ser el propio
#     cuadrado: 0 rectángulos.
#   Tríos sin E: 4 triángulos rectángulos de área 2 (como en REPETIDOS).
#   Tríos con E:
#     ABE: 4, 17, 17 -> 17 < 21 acutángulo, área 2·4/2 = 4
#     CDE: 4, 5, 5   -> 5 < 9   acutángulo, área 2·2/2 = 2
#     ACE: 5, 8, 17  -> 17 > 13 obtusángulo (no se cuenta)
#     BDE: 5, 8, 17  -> obtusángulo
#     ADE: 4, 5, 17  -> obtusángulo
#     BCE: 4, 5, 17  -> obtusángulo
#   Total: 1 cuadrado, 2 acutángulos, 4 rectángulos = 7 figuras.
#   Áreas ordenadas: 2, 2, 2, 2, 2, 4, 4.
MIXTA = [(0, 0), (2, 0), (2, 2), (0, 2), (1, 4)]


class TestCasosLimite(unittest.TestCase):
    """Entradas sin figuras o con pocos puntos a lo largo de todo el flujo."""

    def test_lista_vacia(self):
        figuras = detectar_figuras([[]])
        items, por_tipo = menu._preparar_datos(figuras)

        self.assertEqual(figuras, [])
        self.assertEqual(items, [])
        self.assertTrue(all(grupo == [] for grupo in por_tipo.values()))
        self.assertEqual(menu._normalizar_listas([[]]), [{"nombre": "Lista 1", "puntos": []}])

    def test_menos_puntos_de_los_necesarios(self):
        # Dos puntos: ninguna figura.
        self.assertEqual(detectar_figuras([[(0, 0), (1, 0)]]), [])

        # Tres puntos: no hay cuadriláteros. Lados² 1, 1, 2 -> 2 == 1 + 1,
        # triángulo rectángulo de área 1·1/2 = 0,5.
        figuras = detectar_figuras([[(0, 0), (1, 0), (0, 1)]])
        items, por_tipo = menu._preparar_datos(figuras)

        self.assertEqual(_tipos(figuras), ["triangulo rectangulo"])
        self.assertEqual(figuras[0].area, 0.5)
        self.assertEqual(len(por_tipo["triangulo rectangulo"]), 1)
        self.assertEqual(por_tipo["rectangulo"] + por_tipo["cuadrado"], [])
        self.assertEqual(items[0].nombre, "Triángulo rectángulo 1")

    def test_puntos_repetidos(self):
        figuras = detectar_figuras([REPETIDOS])

        self.assertEqual(
            _conteo(figuras),
            {"rectangulo": 0, "cuadrado": 1,
             "triangulo acutangulo": 0, "triangulo rectangulo": 4},
        )
        self.assertEqual([f.area for f in figuras], [2.0, 2.0, 2.0, 2.0, 4.0])
        # Ninguna figura usa un vértice repetido.
        for figura in figuras:
            vertices = _vertices(figura)
            self.assertEqual(len(vertices), len(set(vertices)))


class TestFigurasRotadas(unittest.TestCase):
    """Figuras no alineadas con los ejes, desde la lista hasta el FiguraItem."""

    def test_cuadrado_rotado(self):
        items, por_tipo = menu._preparar_datos(detectar_figuras([CUADRADO_ROTADO]))

        self.assertEqual(len(por_tipo["cuadrado"]), 1)
        self.assertEqual(por_tipo["rectangulo"], [])
        cuadrado = por_tipo["cuadrado"][0]
        self.assertEqual(cuadrado.area, 5.0)
        self.assertEqual(set(cuadrado.vertices), set(CUADRADO_ROTADO))
        self.assertEqual(len(cuadrado.aristas), 4)
        self.assertEqual([i.area for i in por_tipo["triangulo rectangulo"]], [2.5] * 4)
        self.assertEqual(len(items), 5)

    def test_rectangulo_rotado(self):
        items, por_tipo = menu._preparar_datos(detectar_figuras([RECTANGULO_ROTADO]))

        self.assertEqual(len(por_tipo["rectangulo"]), 1)
        self.assertEqual(por_tipo["cuadrado"], [])
        rectangulo = por_tipo["rectangulo"][0]
        self.assertEqual(rectangulo.area, 4.0)
        self.assertEqual(set(rectangulo.vertices), set(RECTANGULO_ROTADO))
        # Cada arista es perpendicular a la siguiente (producto punto 0).
        for (p, q), (_, r) in zip(rectangulo.aristas, rectangulo.aristas[1:] + rectangulo.aristas[:1]):
            u = (q[0] - p[0], q[1] - p[1])
            v = (r[0] - q[0], r[1] - q[1])
            self.assertEqual(u[0] * v[0] + u[1] * v[1], 0)
        self.assertEqual([i.area for i in por_tipo["triangulo rectangulo"]], [2.0] * 4)
        self.assertEqual(len(items), 5)


class TestListasMixtasYAreasIguales(unittest.TestCase):

    def test_lista_con_varios_tipos(self):
        figuras = detectar_figuras([MIXTA])

        self.assertEqual(
            _conteo(figuras),
            {"rectangulo": 0, "cuadrado": 1,
             "triangulo acutangulo": 2, "triangulo rectangulo": 4},
        )
        acutangulos = [f for f in figuras if f.tipo == "triangulo acutangulo"]
        self.assertEqual(
            {frozenset(_vertices(f)): f.area for f in acutangulos},
            {
                frozenset({(0, 0), (2, 0), (1, 4)}): 4.0,
                frozenset({(2, 2), (0, 2), (1, 4)}): 2.0,
            },
        )

    def test_areas_iguales_conservan_orden_de_llegada(self):
        # detectar_figuras entrega, antes de ordenar:
        #   [cuadrado 4, acutángulo ABE 4, acutángulo CDE 2, 4 rectángulos de 2]
        # Merge Sort es estable (mezcla con <=), así que a igual área se
        # conserva ese orden de llegada.
        figuras = detectar_figuras([MIXTA])

        self.assertEqual([f.area for f in figuras], [2.0] * 5 + [4.0] * 2)
        self.assertEqual(
            _tipos(figuras),
            ["triangulo acutangulo"] + ["triangulo rectangulo"] * 4
            + ["cuadrado", "triangulo acutangulo"],
        )

    def test_areas_iguales_en_listas_distintas(self):
        # Dos cuadrados unitarios en listas separadas: cada lista da
        # 1 cuadrado de área 1 y 4 triángulos rectángulos de área 0,5.
        lista1 = [(0, 0), (1, 0), (1, 1), (0, 1)]
        lista2 = [(5, 5), (6, 5), (6, 6), (5, 6)]
        items, por_tipo = menu._preparar_datos(detectar_figuras([lista1, lista2]))

        self.assertEqual([i.area for i in items], [0.5] * 8 + [1.0] * 2)
        cuadrados = por_tipo["cuadrado"]
        self.assertEqual([c.nombre for c in cuadrados], ["Cuadrado 1", "Cuadrado 2"])
        # A igual área, el cuadrado de la primera lista va primero.
        self.assertEqual(set(cuadrados[0].vertices), set(lista1))
        self.assertEqual(set(cuadrados[1].vertices), set(lista2))


class TestConversionFiguraItem(unittest.TestCase):
    """Figura -> FiguraItem con los datos reales de main.py."""

    @classmethod
    def setUpClass(cls):
        cls.listas = listas_ejemplo()
        cls.figuras = detectar_figuras(cls.listas)
        cls.items, cls.por_tipo = menu._preparar_datos(cls.figuras)

    def test_no_se_pierden_figuras(self):
        self.assertEqual(len(self.items), len(self.figuras))
        self.assertEqual(sum(len(g) for g in self.por_tipo.values()), len(self.figuras))
        self.assertEqual({id(i.figura) for i in self.items}, {id(f) for f in self.figuras})

    def test_conserva_tipo_area_y_puntos(self):
        for item in self.items:
            figura = item.figura
            self.assertEqual(item.clave, figura.tipo)
            self.assertEqual(item.tipo_original, figura.tipo)
            self.assertEqual(item.area, figura.area)
            self.assertEqual(item.aristas, list(figura.puntos))
            self.assertEqual(item.vertices, _vertices(figura))
            esperados = 4 if figura.tipo in ("rectangulo", "cuadrado") else 3
            self.assertEqual(len(item.vertices), esperados)
            self.assertEqual(len(item.aristas), esperados)

    def test_vertices_pertenecen_a_una_lista_de_entrada(self):
        for item in self.items:
            self.assertTrue(
                any(set(item.vertices) <= set(lista) for lista in self.listas),
                item.nombre,
            )

    def test_nombres_unicos_y_numerados_por_area(self):
        for clave, grupo in self.por_tipo.items():
            singular = menu.TIPOS_POR_CLAVE[clave]["singular"]
            self.assertEqual(
                [i.nombre for i in grupo],
                [f"{singular} {n}" for n in range(1, len(grupo) + 1)],
            )

    def test_cuadrados_no_se_cuentan_como_rectangulos(self):
        # Lista 1: rectángulo 4x3 (área 12). Lista 2: cuadrados de lado 3 y 2
        # (áreas 9 y 4). Lista 4: rectángulos 5x2 (área 10) y, con los puntos
        # (0,5), (7,5), (7,8), (0,8), uno de 7x3 (área 21).
        self.assertEqual([i.area for i in self.por_tipo["cuadrado"]], [4.0, 9.0])
        self.assertEqual([i.area for i in self.por_tipo["rectangulo"]], [10.0, 12.0, 21.0])
        cuadrados = {frozenset(i.vertices) for i in self.por_tipo["cuadrado"]}
        rectangulos = {frozenset(i.vertices) for i in self.por_tipo["rectangulo"]}
        self.assertEqual(cuadrados & rectangulos, set())


class TestMergeSortEnLaIntegracion(unittest.TestCase):

    def test_orden_ascendente_global_y_por_tipo(self):
        items, por_tipo = menu._preparar_datos(detectar_figuras(listas_ejemplo()))
        areas = [i.area for i in items]
        self.assertTrue(all(a <= b for a, b in zip(areas, areas[1:])))
        for grupo in por_tipo.values():
            areas = [i.area for i in grupo]
            self.assertTrue(all(a <= b for a, b in zip(areas, areas[1:])))

    def test_la_interfaz_ordena_con_merge_sort(self):
        # La entrada llega desordenada directamente a la interfaz.
        grande = Figura("cuadrado", [((0, 0), (3, 0)), ((3, 0), (3, 3)),
                                     ((3, 3), (0, 3)), ((0, 3), (0, 0))], 9.0)
        chico = Figura("cuadrado", [((0, 0), (1, 0)), ((1, 0), (1, 1)),
                                    ((1, 1), (0, 1)), ((0, 1), (0, 0))], 1.0)

        with mock.patch.object(menu, "ordenar_por_area", wraps=ordenar_por_area) as espia:
            items, por_tipo = menu._preparar_datos([grande, chico])

        espia.assert_called_once()
        self.assertEqual([i.area for i in items], [1.0, 9.0])
        # La numeración se asigna después de ordenar: el menor es "Cuadrado 1".
        self.assertEqual(
            [(i.nombre, i.area) for i in por_tipo["cuadrado"]],
            [("Cuadrado 1", 1.0), ("Cuadrado 2", 9.0)],
        )

    def test_la_preparacion_no_usa_sorted(self):
        figuras = list(reversed(detectar_figuras(listas_ejemplo())))
        original = builtins.sorted
        llamadas = []

        def sorted_espia(*args, **kwargs):
            llamadas.append(args)
            return original(*args, **kwargs)

        with mock.patch("builtins.sorted", sorted_espia):
            items, _ = menu._preparar_datos(figuras)

        self.assertEqual(llamadas, [])
        areas = [i.area for i in items]
        self.assertTrue(all(a <= b for a, b in zip(areas, areas[1:])))


class TestDatosDemostracion(unittest.TestCase):
    """Modo `python -m src.comp.menu`: figuras coherentes con sus listas."""

    def test_cada_figura_de_demostracion_esta_en_una_lista(self):
        listas = [set(l["puntos"]) for l in menu._listas_demostracion()]
        for figura in menu._figuras_demostracion():
            self.assertTrue(any(set(_vertices(figura)) <= l for l in listas), figura.tipo)


def _crear_app(figuras, listas):
    try:
        app = menu.Aplicacion(figuras=figuras, listas_puntos=listas)
    except tk.TclError as error:  # Sin pantalla gráfica.
        raise unittest.SkipTest(f"Tkinter sin pantalla: {error}")
    app.withdraw()
    app.update()
    return app


class TestPantallasTkinter(unittest.TestCase):
    """Pantallas reales con los datos de main.py (ventana oculta)."""

    @classmethod
    def setUpClass(cls):
        cls.listas = listas_ejemplo()
        cls.figuras = detectar_figuras(cls.listas)
        cls.app = _crear_app(cls.figuras, cls.listas)

    @classmethod
    def tearDownClass(cls):
        cls.app.destroy()

    def _mostrar(self, clave):
        self.app.mostrar(clave)
        self.app.update()
        return self.app.pantallas[clave]

    def test_inicio_cuenta_listas_puntos_y_figuras(self):
        inicio = self._mostrar("inicio")
        esperado = _conteo(self.figuras)
        for clave, etiqueta in inicio.valores.items():
            self.assertEqual(etiqueta.cget("text"), str(esperado[clave]))
        self.assertEqual(inicio.total_figuras.cget("text"),
                         f"{len(self.figuras)} figuras encontradas")
        # 5 + 8 + 6 + 10 = 29 puntos.
        self.assertEqual(inicio.total_puntos.cget("text"), "4 listas · 29 puntos")

    def test_pantalla_de_puntos_muestra_cada_lista(self):
        pantalla = self._mostrar("puntos")
        self.assertEqual(len(pantalla.arbol.get_children()), 4)
        for indice, lista in enumerate(self.listas):
            pantalla.arbol.selection_set(str(indice))
            self.app.update()
            self.assertEqual(pantalla.plano._puntos, lista)

    def test_resumen_ordenado_y_con_conteos(self):
        resumen = self._mostrar("resumen")
        filas = [resumen.arbol.item(i, "values") for i in resumen.arbol.get_children()]
        self.assertEqual(len(filas), len(self.figuras))
        self.assertEqual([f[3] for f in filas],
                         [menu._formato_area(f.area) for f in self.figuras])
        areas = [_area_mostrada(f[3]) for f in filas]
        self.assertEqual(areas, [f.area for f in self.figuras])
        self.assertTrue(all(a <= b for a, b in zip(areas, areas[1:])))
        esperado = _conteo(self.figuras)
        for tipo in menu.TIPOS:
            self.assertIn(f"{tipo['plural']}: {esperado[tipo['clave']]}",
                          resumen.conteos.cget("text"))
        self.assertEqual(len(resumen.plano._figuras), len(self.figuras))

    def test_pantallas_por_tipo(self):
        for clave, pantalla in self.app.pantallas_figuras.items():
            self._mostrar(clave)
            esperadas = [f for f in self.figuras if f.tipo == clave]
            filas = [pantalla.arbol.item(i, "values") for i in pantalla.arbol.get_children()]
            self.assertEqual(len(filas), len(esperadas), clave)
            self.assertEqual(pantalla.contador.cget("text"), str(len(esperadas)))
            self.assertEqual([_area_mostrada(f[1]) for f in filas],
                             [f.area for f in esperadas])

            # Se selecciona la primera figura (la de menor área).
            item = pantalla.items[0]
            detalle = pantalla.detalle_texto.cget("text")
            self.assertIn(f"Tipo: {item.tipo_original}", detalle)
            self.assertIn(f"Área: {menu._formato_area(item.area)}", detalle)
            self.assertIn(f"Aristas: {len(item.aristas)}", detalle)
            for x, y in item.vertices:
                self.assertIn(f"({x}, {y})", detalle)
            self.assertEqual(pantalla.detalle_titulo.cget("text"), item.nombre)
            # El plano dibuja exactamente esa figura.
            self.assertEqual(len(pantalla.plano._figuras), 1)
            self.assertEqual(pantalla.plano._figuras[0]["aristas"], item.aristas)

    def test_abrir_figura_desde_el_resumen(self):
        self._mostrar("resumen")
        item = self.app.por_tipo["cuadrado"][1]  # Cuadrado 2, área 9
        self.app.abrir_figura(item)
        self.app.update()
        pantalla = self.app.pantallas_figuras["cuadrado"]
        self.assertEqual(self.app.pantalla_actual, "cuadrado")
        self.assertEqual(pantalla.detalle_titulo.cget("text"), "Cuadrado 2")
        self.assertIn("Área: 9", pantalla.detalle_texto.cget("text"))


class TestDibujoPlano(unittest.TestCase):
    """
    Lo que el plano dibuja realmente en el Canvas (defectos V1 y V2 de la
    revisión visual). La ventana está oculta, así que se fija un tamaño de
    600x560 px para el lienzo.
    """

    @classmethod
    def setUpClass(cls):
        cls.listas = listas_ejemplo()
        cls.figuras = detectar_figuras(cls.listas)
        cls.app = _crear_app(cls.figuras, cls.listas)
        cls.plano = menu.PlanoCartesiano(cls.app)

    @classmethod
    def tearDownClass(cls):
        cls.app.destroy()

    def _dibujar(self, accion):
        with mock.patch.object(self.plano, "winfo_width", return_value=600), \
             mock.patch.object(self.plano, "winfo_height", return_value=560):
            accion()

    def _ovalos(self):
        return [i for i in self.plano.find_all() if self.plano.type(i) == "oval"]

    def test_v1_cada_punto_suelto_tiene_marcador(self):
        # Lista 4: 10 puntos distintos -> 10 círculos (antes: 0, solo etiquetas).
        lista = self.listas[3]
        self._dibujar(lambda: self.plano.mostrar_puntos(lista))
        self.assertEqual(len(self._ovalos()), len(set(lista)))

    def test_v2_leyenda_por_figura_con_pocas_figuras(self):
        # 3 rectángulos (<= 5) -> una línea por figura con su área.
        items = self.app.por_tipo["rectangulo"]
        self._dibujar(lambda: self.plano.mostrar_figuras(items))
        textos = [t for _, t in self.plano._entradas_leyenda()]
        self.assertEqual(textos, ["Rectángulo 1 · área 10",
                                  "Rectángulo 2 · área 12",
                                  "Rectángulo 3 · área 21"])

    def test_v2_leyenda_resumida_por_tipo_con_muchas_figuras(self):
        # 79 figuras -> 4 líneas (una por tipo) con 3, 2, 27 y 47.
        self._dibujar(lambda: self.plano.mostrar_figuras(self.app.items))
        textos = [t for _, t in self.plano._entradas_leyenda()]
        self.assertEqual(textos, ["Rectángulos · 3 figura(s)",
                                  "Cuadrados · 2 figura(s)",
                                  "Triángulos acutángulos · 27 figura(s)",
                                  "Triángulos rectángulos · 47 figura(s)"])

    def test_v2_la_leyenda_no_tapa_ninguna_figura(self):
        # Todo vértice dibujado debe quedar por debajo del borde inferior
        # del recuadro de la leyenda.
        for items in (self.app.items, self.app.por_tipo["triangulo rectangulo"],
                      self.app.por_tipo["cuadrado"]):
            self._dibujar(lambda: self.plano.mostrar_figuras(items))
            recuadro = [i for i in self.plano.find_all()
                        if self.plano.type(i) == "rectangle"]
            self.assertEqual(len(recuadro), 1)
            borde_inferior = self.plano.coords(recuadro[0])[3]
            for ovalo in self._ovalos():
                y_superior = self.plano.coords(ovalo)[1]
                self.assertGreater(y_superior, borde_inferior)


if __name__ == "__main__":
    unittest.main()
